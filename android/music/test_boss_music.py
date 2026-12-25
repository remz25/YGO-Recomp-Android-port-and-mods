"""Test of native/boss_music.cpp with the engine's own mixer, on the patched game in mGBA.

    python3 music/test_boss_music.py wct2004_europe.gba saved_game.sav boss-music.wctmusic path/to/gbarecomp

The save must hold a campaign whose first opponent, Tea, can be chosen. Opponent and mode are then written into the running duel.
"""
import ctypes as C, os, struct, subprocess, sys, tempfile
from pathlib import Path
import numpy as np
import make_boss_music as M

HERE = Path(__file__).resolve().parent
DRIVER, OPPONENT, MODE, STEP3, MODE_STEP = 0x03005390, 0x030046F0, 0x03000290, 0x030046DB, 0x030046FB
CAMPAIGN = 0x0802F319
YUGI, KAIBA, BAKURA = 0, 1, 2
ALWAYS = {5: YUGI, 28: YUGI, 22: KAIBA, 3: BAKURA, 25: BAKURA}
BOSSES = {16: BAKURA, 8: BAKURA, 10: YUGI, 22: KAIBA, 26: BAKURA, 14: KAIBA, 11: YUGI, 13: YUGI, 20: KAIBA, 28: YUGI}   # shadow/shadow.toml


def patched(rom, ips):
    out, i = bytearray(rom), 5
    while ips[i:i + 3] != b"EOF":
        at, n = int.from_bytes(ips[i:i + 3], "big"), int.from_bytes(ips[i + 3:i + 5], "big")
        i += 5
        if n:
            out[at:at + n] = ips[i:i + n]
            i += n
        else:
            n = int.from_bytes(ips[i:i + 2], "big")
            out[at:at + n] = ips[i + 2:i + 3] * n
            i += 3
    return bytes(out)


class Duel(M.Game):
    def __init__(self, rom, save, shim):
        super().__init__(rom)
        self.keys, core = set(), self.core
        self.pad = C.CFUNCTYPE(C.c_int16, *[C.c_uint] * 4)(lambda port, device, index, key: int(key in self.keys))
        core.retro_set_input_state(self.pad)
        core.retro_get_memory_data.restype, core.retro_serialize_size.restype = C.c_void_p, C.c_size_t
        C.memmove(core.retro_get_memory_data(0), save, 32768)
        core.retro_reset()
        for _ in range(500):
            core.retro_run()
        for key in (3, 3, 3, 8, 8, 8, 8, 8, 8):                 # Start until "Continue", then A into the duel
            self.keys = {key}
            self.frames(4)
            self.keys = set()
            self.frames(180)
        self.state = C.create_string_buffer(core.retro_serialize_size())
        core.retro_serialize(self.state, C.c_size_t(len(self.state)))
        self.shim = shim
        shim.shim_mix.argtypes, shim.shim_start.argtypes = [C.c_void_p, C.c_size_t], [C.c_void_p]
        shim.shim_start(self.work_ram)

    def frames(self, n):
        for _ in range(n):
            self.core.retro_run()

    def load(self):
        self.core.retro_unserialize(self.state, C.c_size_t(len(self.state)))
        self.shim.shim_snapshot_loaded()

    def r(self, at, n=1): return int.from_bytes(C.string_at(self.work_ram + at - 0x03000000, n), "little")
    def w(self, at, value, n=1): C.memmove(self.work_ram + at - 0x03000000, value.to_bytes(n, "little"), n)

    def step(self, n):                                          # -> what is heard
        out = []
        for _ in range(n):
            self.sound.clear()
            self.core.retro_run()
            pcm = C.create_string_buffer(b"".join(self.sound))
            self.shim.shim_mix(C.addressof(pcm), len(pcm) // 4)
            self.shim.shim_frame()
            out.append(pcm.raw[:len(pcm) // 4 * 4])
        return np.frombuffer(b"".join(out), "<i2").reshape(-1, 2)[:, 0].astype(float)

    def against(self, opponent, mode=CAMPAIGN, step=None):
        self.load()
        self.w(OPPONENT, self.r(OPPONENT) & 0xC1 | 1 << 1)
        self.step(80)                                           # Tea: what played before has faded
        self.w(OPPONENT, self.r(OPPONENT) & 0xC1 | opponent << 1)
        self.w(MODE, mode, 4)
        if step is not None:
            self.w(MODE_STEP, step), self.w(STEP3, 1)
        self.step(20)
        return self.shim.shim_theme()


def check(what, good, *more):
    print("PASS" if good else "FAIL", what, *more)
    check.failed |= not good


def main():
    rom, save, music, engine = sys.argv[1:5]
    rom = patched(open(rom, "rb").read(), (HERE.parent / "payload/mods/card-patches/BYWP/new-cards.ips").read_bytes())
    save, music = open(save, "rb").read(), open(music, "rb").read()
    folder = Path(tempfile.mkdtemp())
    subprocess.run(["g++", "-std=c++20", "-O2", "-shared", "-fPIC", f"-I{engine}/src/gba", HERE / "test_shim.cpp", f"{engine}/src/gba/mod_audio.cpp",
                    "-o", folder / "shim.so"], check=True)
    os.chdir(folder)
    shim = C.CDLL(str(folder / "shim.so"))
    game = Duel(rom, save, shim)
    level = lambda x: round(x.std())

    check("no music file: Yugi's duel keeps the game's music", game.against(5) == -1 and game.r(DRIVER + 0x331) == 16)
    os.mkdir("music")
    damaged = bytearray(music)
    damaged[1000] ^= 1
    open("music/boss-music.wctmusic", "wb").write(damaged)
    check("a damaged file counts as none", game.against(5) == -1)
    open("music/boss-music.wctmusic", "wb").write(music)

    got = {o: game.against(o) for o in range(1, 29)}
    check("campaign: only Yugi, Kaiba and Bakura", got == {o: ALWAYS.get(o, -1) for o in got}, got)
    code = struct.unpack_from("<12I", rom, 0xDA0000)
    for name, mode, step in (("boss duel", code[0], 6), ("Duelist Cup", code[11], 5)):
        got = {o: game.against(o, mode, step) for o in range(1, 29)}
        check(name + ": the ten bosses and those three", got == {**{o: -1 for o in got}, **ALWAYS, **BOSSES}, got)

    game.load()
    own = level(game.step(600))
    game.against(3)
    x = game.step(int(66 * 59.7275))                            # Bakura's round is the shortest: 61.7 s
    check("loudness", 0.7 < level(x) / own < 1.4, f"theme {level(x)}, the game's music {own}")
    check("goes on after a round without a gap", level(x[-2 * M.RATE:]) > 500 and game.shim.shim_theme() == BAKURA)

    game.against(5)
    shim.shim_setting(1)
    game.step(60)
    check("switched off in the duel: the game's music is back", shim.shim_theme() == -1 and game.r(DRIVER + 0x331) == 16)
    shim.shim_setting(0)
    game.step(2)
    check("switched on again", shim.shim_theme() == YUGI)
    shim.shim_snapshot_loaded()
    check("goes on after a snapshot is loaded", level(game.step(30)[-M.RATE // 4:]) > 500)

    game.w(DRIVER + 0x333, 0), game.w(DRIVER + 0x332, 16)       # as 0x08085908 does
    x = game.step(90)
    check("the game fades out: the theme too", shim.shim_theme() == -1 and level(x[-M.RATE // 4:]) < 50, [level(q) for q in np.array_split(x, 9)])
    game.w(DRIVER + 0x31E, 11, 2), game.w(DRIVER + 0x335, 0)
    x = game.step(60)
    check("the jingle after it is heard", game.r(DRIVER + 0x322) == 11 and level(x) > 500 and shim.shim_theme() == -1)
    sys.exit(check.failed)


check.failed = False
if __name__ == "__main__":
    main()
