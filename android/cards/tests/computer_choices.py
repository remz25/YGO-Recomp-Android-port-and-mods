"""Test of systems/ai.s: what the computer does in its main phase, in made-up situations, in a CPU emulator.

    pip install unicorn
    python3 cards/tests/computer_choices.py path/to/your_rom.gba

Runs each situation 16 times with other random numbers and prints what it did without and with the new code.
A test of decisions only: that a chosen card then works has to be seen in the game.
"""
import collections, struct, sys
import championship_emulator as emulator
from championship_emulator import *

KIDS, STATS, PLAYER, SIDE, ZONE, HAND, DECK = 0x99A66, 0x663A04, 0x201BFB4, 0x13C4, 0x98, 0x201DA1C, 0x201DC9C
original = open(sys.argv[1], "rb").read()
number = {}
for i in range(1138):
    a = 0x56E00C + struct.unpack_from("<I", ROM, 0x58ACF4 + 4 * (6 * i + 1))[0]
    number[ROM[a:ROM.index(0, a)].decode("cp1252")] = i + 1
names = {v: k for k, v in number.items()}
DEFENCE, SET = "[d]", "(d)"


class Computer(G):
    def __init__(self, rom):
        emulator.ROM = rom
        super().__init__()
        for at, size in ((0x5000000, 0x1000), (0x6000000, 0x20000), (0x7000000, 0x1000)):
            self.u.mem_map(at, size)
        self.u.hook_add(4, self.summons, begin=0x8071148, end=0x8071149)        # the routine that places a monster

    def number(self, at): return struct.unpack("<H", self.r(at, 2))[0] & 0x7FFF

    def summons(self, u, *_):
        attack = u.mem_read(u.reg_read(UC_ARM_REG_SP), 1)[0]
        self.did = ("attack with" if attack else "set") + " " + names[self.number(HAND + 8 * u.reg_read(UC_ARM_REG_R1))]
        u.emu_stop()

    def call(self, f):
        self.u.reg_write(UC_ARM_REG_SP, 0x3007E00)
        self.u.reg_write(UC_ARM_REG_LR, 0x8FFFFF1)
        self.u.emu_start(f | 1, 0x8FFFFF0, count=30000000)
        return self.u.reg_read(UC_ARM_REG_R0)

    def decide(self, seed, you=(), its=(), hand=(), traps=(), opponent=20, lp=(8000, 8000), left=30, deck=(), championship=False):
        self.w(0x2000000, bytes(0x40000))
        self.w(0x3000000, bytes(0x8000))
        self.w(0x300028E, [0x03, 0x16])                                         # copy with the CPU, not by DMA
        self.w(0x3000040, struct.pack("<I", seed * 7919 + 1))
        self.w(0x3000290, struct.pack("<I", ENTRY(2) | 1 if championship else 0x802F319))
        self.w(0x30046F0, [opponent << 1])
        self.w(0x201E780, struct.pack("<HH", 5, 0xCA))                          # turn 5, the computer's main phase
        for p, monsters in enumerate((you, its)):
            at = PLAYER + SIDE * p
            self.w(at, struct.pack("<HBB", lp[p], len(hand) if p else 0, left))
            for z, m in enumerate(monsters):
                flags = {SET: 1, DEFENCE: 3}.get(m[:3], 2)
                self.w(at + 0x1C + ZONE * z, struct.pack("<HB5xBxBBB", number[m[3:] if flags != 2 else m] | p << 15, 4, 1, flags, 0x24, 1))
        for z, card in enumerate(traps):
            self.w(PLAYER + 0x1C + ZONE * (5 + z), struct.pack("<HB8xB", number[card], 4, 0x20))
            self.w(PLAYER + 0x1C + ZONE * (5 + z) + 0x94, [0xC0, 7])
        for i, card in enumerate(hand):
            self.w(HAND + 8 * i, struct.pack("<H", number[card] | 0x8000))
        for i in range(left):
            self.w(DECK + 8 * i, struct.pack("<H", number[deck[i] if i < len(deck) else "Celtic Guardian"] | 0x8000))
        self.w(0x20154F4, struct.pack("<I", opponent > 10))
        self.did = None
        for _ in range(60):
            done = self.call(0x8076720)
            if self.did:
                return self.did
            if self.r(0x2015516, 1)[0] == 0xC8:
                return "play " + names[self.number(HAND + 8 * self.r(0x201551B, 1)[0])]
            if done == 1:
                return "nothing"
        return "LOOP"


BLUE, KEEP = "Blue-Eyes White Dragon", ["Celtic Guardian", "Axe Raider", "Vorse Raider"]
CASES = [       # situation, what it is, what it should do (all 16 times), or None if it is a matter of chance
    ("could win a battle, draw card in hand", dict(you=["Celtic Guardian"], hand=["Vorse Raider", "Pot of Greed"]), "play Pot of Greed"),
    ("the same with 5 cards left", dict(you=["Celtic Guardian"], hand=["Vorse Raider", "Pot of Greed"], left=5), "attack with Vorse Raider"),
    ("Dark Hole, three monsters against a set one", dict(you=[SET + "Aqua Madoor"], its=KEEP, hand=["Dark Hole"]), "nothing"),
    ("Dark Hole, Blue-Eyes against none", dict(you=[BLUE], hand=["Dark Hole", "Celtic Guardian"]), "play Dark Hole"),
    ("Dark Hole, Blue-Eyes against one", dict(you=[BLUE], its=KEEP[:1], hand=["Dark Hole"]), "play Dark Hole"),
    ("Dark Hole, Blue-Eyes against three", dict(you=[BLUE], its=KEEP, hand=["Dark Hole"]), "nothing"),
    ("the same with 2000 Life Points", dict(you=[BLUE], its=KEEP, hand=["Dark Hole"], lp=(8000, 2000)), "play Dark Hole"),
    ("Dark Hole, White Hole set, opponent 3", dict(you=[BLUE], its=KEEP[:1], hand=["Dark Hole"], traps=["White Hole"], opponent=3), None),
    ("Dark Hole, White Hole set, opponent 8", dict(you=[BLUE], its=KEEP[:1], hand=["Dark Hole"], traps=["White Hole"], opponent=8), None),
    ("Dark Hole, White Hole set, 3, Championship", dict(you=[BLUE], its=KEEP[:1], hand=["Dark Hole"], traps=["White Hole"], opponent=3, championship=True), None),
    ("Raigeki, two weak monsters", dict(you=KEEP[:2], hand=["Vorse Raider", "Raigeki"]), "play Raigeki"),
    ("Raigeki, one weak monster", dict(you=KEEP[:1], hand=["Vorse Raider", "Raigeki"]), "attack with Vorse Raider"),
    ("Feather Duster, a set card", dict(you=KEEP[:1], hand=["Vorse Raider", "Harpie's Feather Duster"], traps=["Trap Hole"]), "play Harpie's Feather Duster"),
    ("Heavy Storm, one set card", dict(you=KEEP[:1], hand=["Vorse Raider", "Heavy Storm"], traps=["Trap Hole"]), "play Heavy Storm"),
    ("Heavy Storm, no set card", dict(you=KEEP[:1], hand=["Vorse Raider", "Heavy Storm"]), "attack with Vorse Raider"),
    ("Feather Duster, no set card", dict(you=KEEP[:1], hand=["Vorse Raider", "Harpie's Feather Duster"]), "attack with Vorse Raider"),
    ("no good monster", dict(you=[BLUE], hand=["Skull Servant", "Celtic Guardian", "Big Shield Gardna"]), "set Big Shield Gardna"),
    ("only a Level 7 monster", dict(you=[BLUE], hand=["Dark Magician"]), "nothing"),
    ("empty hand", dict(you=[BLUE]), "nothing"),
    ("winning, Equip Card in hand", dict(you=KEEP[:1], its=["Summoned Skull"], hand=["Axe of Despair"]), "play Axe of Despair"),
    ("the same with three monsters", dict(you=KEEP[:1], its=["Summoned Skull"] * 3, hand=["Axe of Despair"]), "nothing"),
    ("Elegant Egotist, Harpie Lady there", dict(you=[BLUE], its=["Harpie Lady"], hand=["Elegant Egotist"], deck=["Harpie Lady Sisters"]), "play Elegant Egotist"),
    ("Elegant Egotist, no Harpie Lady", dict(you=[BLUE], its=["Vorse Raider"], hand=["Elegant Egotist"], deck=["Harpie Lady Sisters"]), "nothing"),
    ("Ritual of The Masked Beast", dict(you=[BLUE], its=["Summoned Skull", "Vorse Raider"], hand=["Curse of the Masked Beast", "The Masked Beast"]), "play Curse of the Masked Beast"),
    ("7 Completed, it would hang", dict(you=[BLUE], its=["Slot Machine"], hand=["7 Completed"]), "nothing"),
]
patched_rom, bad = emulator.ROM, 0
before, now = Computer(original), Computer(patched_rom)
emulator.ROM = patched_rom
for title, case, wanted in CASES:
    results = [collections.Counter(c.decide(seed, **case) for seed in range(16)) for c in (before, now)]
    ok = wanted is None or results[1] == {wanted: 16}
    bad += not ok
    print("ok  " if ok else "BAD ", title, "|", *(", ".join(f"{k} {v}" for k, v in sorted(r.items())) + " |" for r in results))
print("PASS" if not bad else f"{bad} FAILED")
sys.exit(bad)
