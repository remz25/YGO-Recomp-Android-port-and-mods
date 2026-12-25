"""Test of the ROM that make_gba.py makes, in mGBA.

    python3 gba/test_gba.py out.gba saved_game.sav [field.png]

The save must hold a campaign whose first opponent, Tea, can be chosen. Opponent, mode and cards are then written into the running duel.
"""
import pathlib, struct, sys
import ctypes as C
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "music"))
import make_boss_music as M
from test_boss_music import ALWAYS, BOSSES, CAMPAIGN, DRIVER, MODE, MODE_STEP, OPPONENT, STEP3, check
check.failed = False
STATE, MUSIC, NONE = 0x02032000, 0x02032008, 255
THEME = MUSIC + 20 + 4 + 1                      # hack.c: State
FACES = 120
KEYS = dict(B=0, select=2, start=3, up=4, down=5, left=6, right=7, A=8)
ZONE = lambda player, zone: 0x0201BFD0 + 0x13C4 * player + 0x98 * zone


class Game(M.Game):
    def __init__(self, rom, save):
        super().__init__(rom)
        self.rom, self.keys, core, self.memory, self.picture = rom, set(), self.core, {}, None
        T = C.CFUNCTYPE

        def environment(command, data):
            if command & 0xFFFF in (9, 31):
                C.cast(data, C.POINTER(C.c_char_p))[0] = b"/tmp"
                return True
            if command & 0xFFFF == 36:
                r = C.cast(data, C.POINTER(M.Ranges))[0]
                self.memory = {x.start: (x.ptr + x.offset, x.len) for x in r.ranges[:r.count] if x.ptr}
                return True
            return False

        def video(data, w, h, pitch):
            if data: self.picture = C.string_at(data, pitch * h), w, h, pitch
        self.more = T(C.c_bool, C.c_uint, C.c_void_p)(environment), T(None, C.c_void_p, C.c_uint, C.c_uint, C.c_size_t)(video), \
            T(C.c_int16, *[C.c_uint] * 4)(lambda port, device, index, key: int(key in self.keys))
        core.retro_set_environment(self.more[0]), core.retro_set_video_refresh(self.more[1]), core.retro_set_input_state(self.more[2])
        core.retro_unload_game()
        assert core.retro_load_game(C.byref(M.Info(b"game.gba", C.cast(self.buffer, C.c_void_p), len(rom), None)))
        core.retro_get_memory_data.restype, core.retro_serialize_size.restype = C.c_void_p, C.c_size_t
        C.memmove(core.retro_get_memory_data(0), save, 32768)
        core.retro_reset()
        self.step(500)
        for key in ("start",) * 3 + ("A",) * 6:
            self.press(key, 180)
        self.state = self.save()

    def at(self, a):
        for start, (p, n) in self.memory.items():
            if start <= a < start + n: return p + a - start
        raise KeyError(hex(a))

    def r(self, a, n=1): return int.from_bytes(C.string_at(self.at(a), n), "little")
    def w(self, a, value, n=1): C.memmove(self.at(a), value if isinstance(value, bytes) else value.to_bytes(n, "little"), len(value) if isinstance(value, bytes) else n)

    def step(self, n):
        self.sound.clear()
        for _ in range(n): self.core.retro_run()
        return np.frombuffer(b"".join(self.sound), "<i2").reshape(-1, 2).astype(float)

    def press(self, key, wait=20):
        self.keys = {KEYS[key]}
        self.step(4)
        self.keys = set()
        self.step(wait)

    def save(self):
        b = C.create_string_buffer(self.core.retro_serialize_size())
        assert self.core.retro_serialize(b, C.c_size_t(len(b)))
        return b

    def load(self, state=None): assert self.core.retro_unserialize(state or self.state, C.c_size_t(len(self.state)))

    def image(self):
        from PIL import Image
        data, w, h, pitch = self.picture
        return Image.frombuffer("RGB", (w, h), data, "raw", "BGR;16" if pitch < 4 * w else "BGRX", pitch, 1).copy()

    def theme(self): return self.r(THEME) if self.r(MUSIC, 4) else NONE

    def against(self, opponent, mode=CAMPAIGN, step=None):
        self.load()
        self.w(OPPONENT, self.r(OPPONENT) & 0xC1 | opponent << 1)
        self.w(MODE, mode, 4)
        if step is not None:
            self.w(MODE_STEP, step), self.w(STEP3, 1)
        self.step(20)
        return self.theme()


def music(game):
    got = {o: game.against(o) for o in range(1, 29)}
    check("campaign: only Yugi, Kaiba and Bakura", got == {o: ALWAYS.get(o, NONE) for o in got}, got)
    code = struct.unpack_from("<12I", game.rom, 0xDA0000)
    for name, mode, step in (("boss duel", code[0], 6), ("Duelist Cup", code[11], 5)):
        got = {o: game.against(o, mode, step) for o in range(1, 29)}
        check(name + ": the ten bosses and those three", got == {**{o: NONE for o in got}, **ALWAYS, **BOSSES}, got)

    level = lambda x: round(x.std())
    game.load()
    own = level(game.step(600))
    tracks = [struct.unpack_from("<2I", game.rom, 0xDD0000 + 8 * k) for k in range(3)]
    for opponent, k in ((5, 0), (22, 1), (3, 2)):
        game.against(opponent)
        game.step(60)
        a = game.r(MUSIC, 4)
        with_theme = game.step(300)
        want = np.frombuffer(game.rom, "i1", 110000, a - 0x8000000).astype(float)
        t = np.arange(len(with_theme)) * (16777216 / 798) / M.RATE
        want = np.interp(t, np.arange(len(want)), want)
        x = with_theme[:, 0] - with_theme[:, 0].mean()
        lags = [np.corrcoef(x[4000:100000], np.roll(want, s)[4000:100000])[0, 1] for s in range(-200, 1500, 2)]
        check(("Yugi", "Kaiba", "Bakura")[k] + "'s theme is what is heard, on both sides, about as loud as the game's", max(lags) > 0.95 and abs(with_theme[:, 0] - with_theme[:, 1]).max() == 0
              and 0.7 < level(with_theme) / own < 1.4, f"likeness {max(lags):.3f}, loudness {level(with_theme)}, the game's music {own}")
    game.against(3)
    start, end = tracks[2]
    game.w(MUSIC, end - 16 * 100, 4)
    x = game.step(60)
    check("goes on after a round", start < game.r(MUSIC, 4) < start + 30000 and level(x[-8000:]) > 500)
    game.w(DRIVER + 0x333, 0), game.w(DRIVER + 0x332, 16)               # as 0x08085908 does
    x = game.step(150)
    check("fades out with the game, in about a second", game.theme() == NONE and level(x[-8000:]) < 50 and level(x[:8000]) > 500, level(x[:8000]), level(x[-8000:]))
    game.against(5)
    game.w(OPPONENT, game.r(OPPONENT) & 0xC1 | 2)                       # Tea: the game's own again
    game.step(200)
    check("the game's music comes back by itself", game.theme() == NONE and game.r(DRIVER + 0x331) == 16, game.r(DRIVER + 0x331))


def pictures(game, out):
    """Every zone full of different face-up cards, more than there are palettes for; then the game's other screens and back."""
    game.load()
    kind = lambda c: struct.unpack_from("<I", game.rom, 0x663A00 + 4 * (c - 1))[0]
    monsters, others = [c for c in range(1, 1139, 37) if kind(c) >> 29], [c for c in range(1, 1139, 5) if not kind(c) >> 29]
    for player in (0, 1):
        for z in range(10):
            card = monsters[player * 5 + z] if z < 5 else others[player * 5 + z - 5]
            game.w(ZONE(player, z), struct.pack("<HB5xBxBBB", card, 4, 0 if z < 5 else 4, 3 if z in (1, 3) else 2, 0x20 * (z >= 5), 0))
    shots = [game.image()]
    for key in ("A", "A", "A", "B", "B", "up", "up", "up", "up", "up", "down", "down", "down", "down", "down", "A", "A", "B", "B"):
        game.press(key, 60)
        shots.append(game.image())
    from PIL import Image
    sheet = Image.new("RGB", (5 * 244, 4 * 164))
    for i, x in enumerate(shots): sheet.paste(x, (i % 5 * 244, i // 5 * 164))
    sheet.save(out)
    faces = [struct.unpack("<HHIBBH", C.string_at(game.at(STATE + FACES + 12 * i), 12)) for i in range(40)]
    seen = {f[0] >> 1 for f in faces if f[0]}
    check("pictures of the cards on the field", len(seen) >= 12, len(seen), "cards, look at", out)


def main():
    game = Game(open(sys.argv[1], "rb").read(), open(sys.argv[2], "rb").read())
    if struct.unpack_from("<I", game.rom, 0xDD0000)[0]: music(game)
    else: print("no music in this ROM")
    if len(sys.argv) > 3: pictures(game, sys.argv[3])
    sys.exit(check.failed)


if __name__ == "__main__":
    main()
