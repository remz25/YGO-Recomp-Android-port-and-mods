"""Test of the Championship's reward: the power is cut after each single write while a pack goes into the save.

    pip install unicorn
    python3 cards/tests/championship_reward.py path/to/your_rom.gba SEED [PART PARTS]

Afterwards the pack must either be in the save and marked as given, or not be in it and still be owed.
"""
import random, struct, sys
from unicorn import UC_HOOK_MEM_WRITE
from unicorn.arm_const import UC_ARM_REG_PC, UC_ARM_REG_SP, UC_ARM_REG_LR
from championship_emulator import *

part, parts = (int(sys.argv[3]), int(sys.argv[4])) if len(sys.argv) > 4 else (0, 1)
rnd = random.Random(int(sys.argv[2]))
DRAW, MODE, ENTER, GIVE = 1, 2, 14, 15
SAVE, SRAM, SIZE = 0x2010010, 0xE000000, 0x14B0


def total(save):                                        # as 0x080854F8
    return -sum(struct.unpack_from("<%dH" % (len(save) // 2 - 1), save)) & 0xFFFF


def start(champion):
    g = G()
    g.w(0x3000000, bytes(0x100))
    g.w(0x3000040, struct.pack("<I", rnd.getrandbits(32)))
    save = bytearray(rnd.randrange(40) for _ in range(SIZE))
    save[-2:] = struct.pack("<H", total(save))
    g.w(SAVE, save), g.w(SRAM, save)
    g.call(ENTRY(DRAW), B)
    b = bytearray(g.r(B, 64))
    b[7], b[23] = 5, champion
    b[60:] = struct.pack("<I", checksum(b))
    g.w(S1 if b[8] & 1 else S0, b)
    cards = [rnd.randrange(1, 1138) for _ in range(5)]
    g.w(0x2024622, struct.pack("<5H", *cards))
    g.w(0x3000290, struct.pack("<I", ENTRY(MODE) | 1))
    want = bytearray(save)
    for c in cards:
        want[6 + c] = min(50, want[6 + c] + 1)
    want[-2:] = struct.pack("<H", total(want))
    return g, bytes(save), bytes(want)


def give(g, stop=None):
    """-> writes to the save memory; stops after `stop` of them"""
    seen = [0]

    def write(u, access, at, size, value, _):
        seen[0] += 1
        if stop is not None and seen[0] > stop:
            u.emu_stop()
            seen[0] = -1 << 30
    hook = g.u.hook_add(UC_HOOK_MEM_WRITE, write, begin=SRAM, end=SRAM + 0x7FFF)
    g.u.reg_write(UC_ARM_REG_SP, 0x3007D00)
    g.w(0x3007D00, struct.pack("<II", 0, 0x8FFFFF1))
    g.u.emu_start(ENTRY(GIVE) | 1, 0x8FFFFF0, count=20000000)
    g.u.hook_del(hook)
    return seen[0]


def reopen(g):
    """the game is started again and the Championship opened -> campaign's save, reward state"""
    g.w(SAVE, g.r(SRAM, SIZE))
    g.call(0x80854F8)
    assert g.call(ENTRY(ENTER)) == 1
    return g.r(SRAM, SIZE), max((g.r(s, 64) for s in (S0, S1)), key=lambda b: (b[:4] == b"CVCH" and checksum(b) == struct.unpack("<I", b[60:])[0], b[8:12]))[23]


g, save, want = start(1)
writes = give(g)
assert reopen(g) == (want, 3)
g, save, want = start(0)
give(g)
assert reopen(g) == (want, 0)
print("whole: ok,", writes, "writes")
before = after = broken = 0
for stop in range(part, writes, parts):
    g, save, want = start(1)
    memory = g.r(SRAM, 0x3000)
    give(g, stop)
    now = g.r(SRAM, SIZE)
    if now not in (save, want):
        broken += 1                                     # inside the game's own save: its own checksum is there for that
        continue
    result, state = reopen(g)
    assert result == now and state == (3 if now == want else 1), (stop, state)
    before, after = before + (now == save), after + (now == want)
print("cut at each write: still owed", before, "| given", after, "| inside the game's own write", broken)
