"""Runs routines of the patched game in a CPU emulator, for the tests beside this file (first argument: the ROM)."""
import pathlib, struct, sys
from unicorn import Uc, UC_ARCH_ARM, UC_MODE_THUMB
from unicorn.arm_const import *

HERE = pathlib.Path(__file__).resolve().parents[1]


def patched():
    rom, ips, p = bytearray(open(sys.argv[1], "rb").read()), (HERE.parent / "payload/mods/card-patches/BYWP/new-cards.ips").read_bytes(), 5
    while ips[p:p + 3] != b"EOF":
        at, n = int.from_bytes(ips[p:p + 3], "big"), int.from_bytes(ips[p + 3:p + 5], "big")
        rom[at:at + n] = ips[p + 5:p + 5 + n]
        p += 5 + n
    return bytes(rom)


ROM = patched()


def code_start():
    return 0x08000000 + ROM.index((HERE / "systems/championship.bin").read_bytes()[:64])


class G:
    def __init__(self):
        self.u = u = Uc(UC_ARCH_ARM, UC_MODE_THUMB)
        for at, size in ((0x2000000, 0x40000), (0x3000000, 0x8000), (0x4000000, 0x1000), (0x8000000, 0x1000000), (0xE000000, 0x10000)):
            u.mem_map(at, size)
        u.mem_write(0x8000000, ROM)

    def call(self, f, *args):
        u = self.u
        u.reg_write(UC_ARM_REG_SP, 0x3007E00)
        u.reg_write(UC_ARM_REG_LR, 0x8FFFFF1)
        for r, v in zip((UC_ARM_REG_R0, UC_ARM_REG_R1, UC_ARM_REG_R2), args):
            u.reg_write(r, v)
        u.emu_start(f | 1, 0x8FFFFF0, count=20000000)
        assert u.reg_read(UC_ARM_REG_PC) & ~1 == 0x8FFFFF0
        return u.reg_read(UC_ARM_REG_R0)

    def w(self, at, data): self.u.mem_write(at, bytes(data))
    def r(self, at, n): return bytes(self.u.mem_read(at, n))



V = code_start()
ENTRY = lambda i: V + struct.unpack_from("<I", ROM, V - 0x8000000 + 4 * i)[0]     # the entries of championship.s
S0, S1, B = 0xE002000, 0xE002100, 0x2030000


def checksum(b):
    h = 0x1505
    for x in b[:60]:
        h = (h * 33 + x) & 0xFFFFFFFF
    return h
