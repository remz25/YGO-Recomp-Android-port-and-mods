"""Tests of the Championship's draw and save block: runs the real code in a CPU emulator.

    pip install unicorn
    python3 cards/tests/championship_draw.py path/to/your_rom.gba SEED DRAWS

Applies the current new-cards.ips in memory. Stops with an assertion if anything is wrong.
"""
import collections, pathlib, random, struct, sys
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


V=code_start(); S0,S1=0xe002000,0xe002100; B=0x2030000
g=G(); s0=int(sys.argv[2]); n=int(sys.argv[3]); T=lambda o:0 if o<=10 else 1 if o<=19 else 2
def names(b): return list(b[16:23])
def cs(b):
    h=0x1505
    for x in b[:60]: h=(h*33+x)&0xffffffff
    return h
cnt=collections.Counter(); wide=0; sets=set(); prev=0; rnd=random.Random(s0)
main=bytes(rnd.randrange(256) for _ in range(0x2000)); g.w(0xe000000,main); tail=bytes(rnd.randrange(256) for _ in range(0x5e00)); g.w(0xe002200,tail)
for i in range(n):
    g.w(0x3000040,struct.pack('<I',rnd.getrandbits(32))); g.call(V+4,B); b=g.r(B,64); a=names(b)
    assert len(set(a))==7 and all(1<=x<=28 for x in a),a
    assert [T(x) for x in a]==[0,1,2,0,1,1,2],a
    assert b[:6]==b'CVCH\x01\x01' and struct.unpack('<I',b[60:])[0]==cs(b) and b[24:60]==bytes(36)
    c=struct.unpack('<I',b[8:12])[0]; assert c==prev+1; prev=c
    assert g.r(S1 if c&1 else S0,64)==b
    cnt.update(a); sets.add(tuple(a))
print('draws',n,'ok; different line-ups',len(sets),'per opponent min/max by band',[(min(cnt[o] for o in r),max(cnt[o] for o in r)) for r in(range(1,11),range(11,20),range(20,29))])
assert g.r(0xe000000,0x2000)==main and g.r(0xe002200,0x5e00)==tail; print('rest of save untouched')
def ens(): g.call(V,B); return g.r(B,64)
cur=ens(); assert names(cur)==a and ens()==cur; print('ensure keeps the draw',a)
new,old=(S1,S0) if prev&1 else (S0,S1)
keepn,keepo=g.r(new,64),g.r(old,64)
bad=0
for i in range(64):                                  # any damaged byte in the newer copy: older one is used
    x=bytearray(keepn); x[i]^=1+rnd.randrange(255); g.w(new,x); r=ens(); assert r==keepo,i
    g.w(new,keepn); x=bytearray(keepo); x[i]^=0x55; g.w(old,x); assert ens()==keepn; g.w(old,keepo)
for k in range(64):                                  # power cut while writing: k bytes done
    g.w(old,keepn[:k]+keepo[k:]); r=ens(); assert r==keepn; g.w(old,keepo)
g.w(S0,bytes(64)); g.w(S1,b'\xff'*64); r=ens(); assert len(set(names(r)))==7 and r[8:12]==b'\1\0\0\0'; print('damage: older copy used; both gone: new draw')
def forge(f):                                         # right checksum, wrong content
    x=bytearray(keepn); f(x); x[60:]=struct.pack('<I',cs(x)); g.w(S0,x); g.w(S1,bytes(64)); return ens()!=bytes(x)
print('refused: opponent 0',forge(lambda x:x.__setitem__(16,0)),'29',forge(lambda x:x.__setitem__(17,29)),'30',forge(lambda x:x.__setitem__(17,30)),'twice',forge(lambda x:x.__setitem__(18,x[16])),'version 2',forge(lambda x:x.__setitem__(4,2)),'not active',forge(lambda x:x.__setitem__(5,0)))
