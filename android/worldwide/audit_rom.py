"""Phase 0 audit of Yu-Gi-Oh! Worldwide Edition (USA): runs the game's own routines in a CPU emulator and checks the facts in audit/*.md.

    pip install unicorn;  python3 worldwide/audit_rom.py worldwide_edition.gba [decks.md]

Changes nothing in the ROM. decks.md: writes the opponents' decks as the game builds them.
"""
import collections, hashlib, struct, sys, zlib
from unicorn import Uc, UC_ARCH_ARM, UC_MODE_THUMB
from unicorn.arm_const import UC_ARM_REG_LR, UC_ARM_REG_R0, UC_ARM_REG_R1, UC_ARM_REG_R2, UC_ARM_REG_R3, UC_ARM_REG_SP

ROM = open(sys.argv[1], "rb").read()
u16 = lambda a: struct.unpack_from("<H", ROM, a)[0]
u32 = lambda a: struct.unpack_from("<I", ROM, a)[0]
text = lambda a: ROM[a & 0xFFFFFF:ROM.index(b"\0", a & 0xFFFFFF)].decode("latin1").strip()
CARDS, IDS, NUMBERS, STATS, NAMES, PROFILE = 1086, 0x833C80, 0x8355FC, 0x832B84, 0x385524, 0x2011C20
name = lambda n: text(NAMES + 64 * n)
results = []


def check(what, ok):
    results.append(ok)
    print("PASS" if ok else "FAIL", what)


class Game:
    def __init__(self):
        self.u = Uc(UC_ARCH_ARM, UC_MODE_THUMB)
        for at, n in ((0, 0x4000), (0x2000000, 0x40000), (0x3000000, 0x8000), (0x4000000, 0x1000), (0x8000000, 0x1000000), (0xE000000, 0x10000)):
            self.u.mem_map(at, n)
        self.u.mem_write(0x8000000, ROM)

    def write(self, at, value, n=2):
        self.u.mem_write(at, value.to_bytes(n, "little"))

    def read(self, at, n=2):
        return int.from_bytes(self.u.mem_read(at, n), "little")

    def call(self, routine, *args):
        for r, v in zip((UC_ARM_REG_R0, UC_ARM_REG_R1, UC_ARM_REG_R2, UC_ARM_REG_R3), args):
            self.u.reg_write(r, v)
        self.u.reg_write(UC_ARM_REG_SP, 0x3007E00)
        self.u.reg_write(UC_ARM_REG_LR, 0x3F01)
        self.u.emu_start(0x8000001 | routine, 0x3F00, count=20000000)
        return self.u.reg_read(UC_ARM_REG_R0)


check("ROM is the audited one", hashlib.sha1(ROM).hexdigest() == "53d4ae06d1b605f8925c53d6c585478d73ff55c0" and zlib.crc32(ROM) == 0x39B5E771)
ids = [u16(IDS + 2 * n) for n in range(CARDS + 1)]
check("card ID table: number -> ID -> number", all(u16(NUMBERS + 2 * ids[n]) == n for n in range(1, CARDS + 1) if ids[n] < 0x7D0))
check("IDs from 0x7D0 are second pictures of ID - 0x7D0", all(u16(NUMBERS + 2 * (ids[n] - 0x7D0)) + 1 == n for n in range(1, CARDS + 1) if ids[n] >= 0x7D0))
check("the last 4 numbers are tokens", [i for i in ids[1083:]] == [0x780, 0x781, 0x782, 0x783])
check("at least 26 unused IDs below 0x600", 0x600 - len({i for i in ids if i < 0x600}) >= 26)
check("free space at the end of the ROM", not ROM[0xBB422D:].strip(b"\0\xff") and len(ROM) - 0xBB422D > 4 << 20)

g = Game()
for k in range(23):
    g.write(PROFILE + 0x216C + 4 * k, 0x10 | k % 8, 4)
g.write(PROFILE + 0x215C, 1000)
events = collections.defaultdict(list)
for day in range(364):
    g.write(PROFILE + 0x2150, day)
    bits = g.call(0x87F88, day)
    for k in range(18):
        if bits >> k & 1:
            events[k].append(day)
week = lambda k: [d // 7 + 1 for d in events[k]]
check("Saturday tournament every week", events[0] == list(range(6, 364, 7)))
check("Challenge Cup starts Friday of weeks 13, 26, 39, 52", week(3) == [13, 26, 39, 52] and {d % 7 for d in events[3]} == {5})
check("K.C. Cup starts Friday of weeks 24 and 48", week(8) == [24, 48] and {d % 7 for d in events[8]} == {5})
check("Ghouls announced on the Sunday of week 8, then every 3 weeks", week(13)[:4] == [8, 11, 14, 17])
check("an event every Tuesday (bit 17)", events[17] == list(range(2, 364, 7)))

owner = [text(u32(0x22FD04 + 24 * k + 4)) for k in range(24)]
decks = {}
for k in range(1, 27):
    g = Game()
    g.call(0x6909C, k)
    p = 0x2018FE4 + 0xD64
    decks[k] = [[g.read(p + at + 4 * i) & 0x7FF for i in range(g.read(p + n, 1))] for at, n in ((0x7C4, 3), (0xA44, 5))]
check("26 opponent decks come from the deck routine", all(d[0] for d in decks.values()))
used_by = collections.defaultdict(list)
for k in range(1, 24):
    for d in sorted({g.call(0x8E20, k, v) & 0xFF for v in (0, 1)}):
        used_by[d].append(owner[k])
check("23 duelists", len({n for v in used_by.values() for n in v}) == 23)

if len(sys.argv) > 2:
    out = ["# Worldwide Edition: opponents' decks", "", "Built by the ROM's own routine (`0x0806909C`) in a CPU emulator [confirmed from ROM]. Lists with fewer than 40 cards are",
           "filled when the duel starts, partly with cards against the player's own deck (`0x0806B260`).",
           "", "Then the game throws out every copy of a card there are more of than allowed (`0x08067B44`; two Premature Burials: none is left) and fills up to 40 with",
           "monsters at random (`0x08068FB0`). What the lists set at `0x02015BEC` is the way of playing: 1 smarter, 0x100 burning, 0x200 Exodia.", ""]
    for k, (main, fusion) in decks.items():
        line = lambda l: ", ".join(f"{n}x {name(c)}" for c, n in collections.Counter(l).items())
        out += [f"## Deck {k}: {', '.join(used_by[k]) or 'no duelist found'} ({len(main)} cards)", "", line(main) + "."] + ([f"\n**Fusion Deck:** {line(fusion)}."] if fusion else []) + [""]
    open(sys.argv[2], "w").write("\n".join(out))
print(f"{sum(results)} of {len(results)} passed")
sys.exit(not all(results))
