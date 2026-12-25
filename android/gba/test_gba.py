"""Test of the ROM that make_gba.py makes, in mGBA.

    python3 gba/test_gba.py out.gba saved_game.sav [music|raigeki|films1|films2|pictures|deck ...] [sheet.png]

Without a name everything is tested, one after the other; the parts do not need each other and can run at the same time.

The save must hold a campaign whose first opponent, Tea, can be chosen. Deck, opponent, mode and cards are then written into the running duel.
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
THEME = MUSIC + 28 + 4 + 1                      # hack.c: State
FACES = 128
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
        for key in ("start",) * 2: self.press(key, 180)
        self.w(0x02010010 + 0x100A, struct.pack("<H", self.number("Raigeki")) * 40)     # deck 1: nothing else, so the hand is known
        menu = self.save()
        for wait in range(1, 40):                                       # who begins depends on the moment: until it is you
            self.load(menu)
            self.step(wait)
            for key in ("start",) + ("A",) * 6: self.press(key, 180)
            self.state = self.save()
            if any(self.r(ZONE(p, z), 2) & 0x7FFF for p in (0, 1) for z in range(10)): continue
            self.w(ZONE(1, 0), struct.pack("<HB5xBxBBB", 100, 4, 0, 2, 0, 0))
            for key in ("A", "right", "right", "A"): self.press(key, 60)
            if self.r(0x0201AA20): break
        else: sys.exit("no duel in which you begin")
        self.load()

    def number(self, name):                                             # of the first card called so
        for i in range(1138):
            at = 0x56E00C + struct.unpack_from("<I", self.rom, 0x58ACF4 + 24 * i + 4)[0]
            if self.rom[at:at + len(name) + 1] == name.encode() + b"\0": return i + 1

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

    def load(self, state=None): assert self.core.retro_unserialize(state or self.state, C.c_size_t(self.core.retro_serialize_size()))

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
        check(("Yugi", "Kaiba", "Bakura")[k] + "'s theme is what is heard, on both sides, about as loud as the game's", max(lags) > 0.93 and abs(with_theme[:, 0] - with_theme[:, 1]).max() == 0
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


def raigeki(game, film=None):
    """Plays Raigeki from the hand (the hand holds nothing else) against monsters written into the duel."""
    CHAIN, COUNT, TILES, COLOURS, BLEND = 0x0201A8E0, 0x0201AA20, 0x06010000, 0x05000200, 0x04000050
    number = [100, 146, 233, 312, 401]

    def play(mine, theirs, caster=0, negated=0, skip=None, opponent=None, record=False):
        game.load()
        if opponent: game.w(OPPONENT, game.r(OPPONENT) & 0xC1 | opponent << 1)
        for player, zones in ((0, mine), (1, theirs)):
            for z in zones: game.w(ZONE(player, z), struct.pack("<HB5xBxBBB", number[z], 4, 0, 2, 0, 0))
        if not theirs: game.w(ZONE(1, 0), struct.pack("<HB5xBxBBB", number[0], 4, 0, 2, 0, 0))        # or it cannot be played
        for key in ("A", "right", "right"): game.press(key, 30)
        game.press("A", 0)
        n = 0
        while not game.r(COUNT) and n < 200: game.step(1); n += 1
        if caster: game.w(CHAIN + 2, game.r(CHAIN + 2) | 1)
        if negated: game.w(CHAIN + 4, game.r(CHAIN + 4) | 4)
        if caster and not theirs: game.w(ZONE(1, 0), bytes(12))
        lights, sounds, shots, before = [], [], [], None
        for i in range(700 if not record else 420):
            blend = game.r(BLEND, 2)
            if not lights or blend != 0x2F00: kept = (C.string_at(game.at(COLOURS), 512), blend)
            if skip is not None and lights.count(True) == skip: game.keys = {KEYS["B"]}
            sounds.append(game.step(1))
            game.keys = set()
            on = game.r(BLEND, 2) == 0x2F00
            if on and not any(lights): before = kept
            if not on and lights and lights[-1]: after = (C.string_at(game.at(COLOURS), 512), game.r(BLEND, 2))
            lights.append(on)
            if record: shots.append(game.image())
        left = [[z for z in range(5) if game.r(ZONE(p, z), 2) & 0x7FFF] for p in (0, 1)]
        return dict(length=lights.count(True), left=left, same=before and before == after, sound=np.concatenate(sounds), shots=shots, first=lights.index(True) if True in lights else None)

    for theirs in ([0], [1, 3], [0, 1, 2, 3, 4]):
        x = play([2], theirs)
        check(f"Raigeki against {len(theirs)}: about 50 frames, once; theirs are destroyed, mine stay; colours and blending as before", 48 <= x["length"] <= 56 and x["left"] == [[2], []] and x["same"], x["length"], x["left"])
    x = play([0, 4], [], caster=1)
    check("the computer's Raigeki strikes your side", 48 <= x["length"] <= 56 and x["left"][0] == [] and x["same"], x["length"], x["left"])
    x = play([], [0, 2], negated=1)
    check("negated: nothing is shown, nothing destroyed", x["length"] == 0 and x["left"] == [[], [0, 2]], x["length"], x["left"])
    x = play([], [0, 2], skip=12)
    check("B ends it at once, the effect happens all the same", x["length"] < 16 and x["left"] == [[], []] and x["same"], x["length"], x["left"])
    x = play([], [0, 2])
    y = x["sound"][x["first"] * 548:(x["first"] + 80) * 548, 0]
    start, end = struct.unpack_from("<2I", game.rom, 0xDD0024)
    want = np.frombuffer(game.rom, "i1", end - start, start - 0x8000000).astype(float)
    want = np.interp(np.arange(30000) * (16777216 / 798) / M.RATE, np.arange(len(want)), want)
    at = max(range(0, 10000, 4), key=lambda k: np.dot(y[k:k + 12000], want[:12000]))
    likeness = np.corrcoef(y[at:at + 12000], want[:12000])[0, 1]
    strike, usual = y[at:at + 6000].std(), y[:4000].std()
    check("thunder is heard as the lightning strikes, and never wraps around", likeness > 0.6 and 3000 < at < 7000 and strike > 1.3 * usual and abs(np.diff(y)).max() < 45000,
          f"likeness {likeness:.2f}, {at / M.RATE:.2f} s after the screen darkens, loudness {strike:.0f} against {usual:.0f} before")
    if film: return play([], [0, 1, 2, 3, 4], opponent=5, record=True)


def films(game, part, sheet=None):
    """The other animations: Raigeki is activated, then its place in the chain is given to the card. Those with a target need a real duel: deck()."""
    CHAIN, COUNT = 0x0201A8E0, 0x0201AA20
    number = [100, 146, 233, 312, 401, 100, 146, 233, 312, 401]
    table, entries = struct.unpack_from("<I", game.rom, 0xDD002C)[0] - 0x8000000, []
    while struct.unpack_from("<I", game.rom, table + 24 * len(entries))[0]: entries.append(struct.unpack_from("<I2H4I", game.rom, table + 24 * len(entries)))
    loud = {hex(e[0]): np.frombuffer(game.rom[table + e[5]:table + e[6]], np.int8).astype(float) for e in entries}
    check("the sounds: none silent, none cut off", all(5 < s.std() < 30 and np.mean(abs(s) > 105) < 0.01 for s in loud.values()), {k: round(s.std()) for k, s in loud.items()})
    resolve = {}                                # Konami ID -> routine
    for k in range(742):
        i, routine = struct.unpack_from("<2I", game.rom, 0xC4313C + 24 * k)
        resolve[i] = routine & ~1
    jobs, rows = [], []
    for routine, card, aimed, you, other, _, _ in entries:
        for n in range(1, 1139):
            i = struct.unpack_from("<H", game.rom, 0x99A64 + 2 * n)[0]
            if resolve.get(i) == routine and card in (0, i) and i not in (0x132D, 0x12FC, 0x138D):
                jobs += [(n, 0, you)] + ([(n, 1, other)] if other != you else [])
                break
    def look(): return [C.string_at(game.at(0x05000000), 1024), game.r(0x04000050, 2), game.r(0x04000052, 2)]
    def play(n, caster, negated=0, skip=0):
        game.load()
        for player in (0, 1):
            for z in range(9): game.w(ZONE(player, z), struct.pack("<HB5xBxBBB", number[z], 4, 0, 2, 0, 0))
        for key in ("A", "right", "right"): game.press(key, 30)
        game.press("A", 0)
        t = 0
        while not game.r(COUNT) and t < 200: game.step(1); t += 1
        game.w(CHAIN, struct.pack("<H", n))
        game.w(CHAIN + 2, game.r(CHAIN + 2) | caster)
        if negated: game.w(CHAIN + 4, game.r(CHAIN + 4) | 4)
        on, before, after, shots = 0, None, None, []
        for _ in range(260 if negated else 420):
            old = look()
            game.keys = {KEYS["B"]} if skip and on == skip else set()
            game.step(1)
            if game.r(0x04000050, 2) == 0x2F00:
                if not on: before = old
                on += 1
                if sheet and on % 8 == 5: shots.append(game.image())
            elif on: after = look(); break
        game.keys = set()
        if shots: rows.append(shots)
        return on, before is not None and before == after
    for n, caster, film in jobs[part::2]:
        length = struct.unpack_from("<H", game.rom, table + film)[0]
        on, same = play(n, caster)
        at = 0x56E00C + struct.unpack_from("<I", game.rom, 0x58ACF4 + 24 * (n - 1) + 4)[0]
        name = game.rom[at:game.rom.index(b"\0", at)].decode("latin1")
        check(f"{name}{' by the opponent' if caster else ''}: shown to its end without a lost frame, colours and blending as before", on == length and same, on, length)
    n = jobs[part][0]
    check("negated: nothing is shown", play(n, 0, negated=1)[0] == 0)
    on, same = play(n, 0, skip=9)
    check("B ends it at once", 9 <= on < 13 and same, on)
    if sheet: strip(rows, sheet)


def strip(rows, path):
    from PIL import Image
    wide = max(len(r) for r in rows)
    out = Image.new("RGB", (wide * 242, len(rows) * 162))
    for y, row in enumerate(rows):
        for x, image in enumerate(row): out.paste(image, (x * 242, y * 162))
    out.save(path)


def deck(rom, save, sheet=None):
    """Whole cards, played by the buttons: Mystical Space Typhoon, Change of Heart, Pot of Greed."""
    rows = []
    plays = {"Mystical Space Typhoon": ["left", "A", "A", "up", "up", "up", "right", "A", "left", "down", "A", "left", "down", "A"], "Change of Heart": ["A", "right", "A", "A", "A", "A", "A"], "Pot of Greed": []}
    for name, keys in plays.items():
        put = lambda g, z, card: Game.w(g, ZONE(1, z), struct.pack("<HB5xBxBBB", card, 4, 0, 2, 0, 0))
        class Only(Game):                       # a deck of forty times this card; the opponent has cards from the first look on
            def number(self, _): return Game.number(self, name)
            def w(self, a, value, n=1):
                Game.w(self, a, value, n)
                if a == ZONE(1, 0) and isinstance(value, bytes): put(self, 6, 743)
        game = Only(rom, save)
        for z, card in enumerate((100, 146, 233, 312, 401)): put(game, z, card)
        put(game, 6, 743)
        for key in ("A", "right", "right"): game.press(key, 30)
        game.press("A", 40)
        on, shots = 0, []
        for i in range(1000):
            game.keys = {KEYS[keys[i // 60]]} if not on and 30 <= i % 60 < 34 and i // 60 < len(keys) else set()
            game.step(1)
            if game.r(0x04000050, 2) == 0x2F00:
                on += 1
                if on % 8 == 5: shots.append(game.image())
            elif on: break
        rows.append(shots)
        game.step(300)
        theirs = [z for z in range(10) if game.r(ZONE(1, z), 2) & 0x7FFF]
        mine = [game.r(ZONE(0, z), 2) & 0x7FFF for z in range(10)]
        done = {"Mystical Space Typhoon": theirs == [0, 1, 2, 3, 4], "Change of Heart": theirs == [1, 2, 3, 4, 6] and mine[0] == 100, "Pot of Greed": theirs == [0, 1, 2, 3, 4, 6] and not any(mine)}[name]
        check(f"{name} in a real duel: shown, then the card does what it says", 40 < on < 70 and done, on, theirs, mine)
    if sheet: strip(rows, sheet)


def main():
    parts = [a for a in sys.argv[3:] if not a.endswith(".png")] or ["music", "raigeki", "films1", "films2", "deck", "pictures"]
    sheet = next((a for a in sys.argv[3:] if a.endswith(".png")), None)
    rom, save = open(sys.argv[1], "rb").read(), open(sys.argv[2], "rb").read()
    game = Game(rom, save) if parts != ["deck"] else None
    if "music" in parts:
        if struct.unpack_from("<I", rom, 0xDD0000)[0]: music(game)
        else: print("no music in this ROM")
    if "raigeki" in parts: raigeki(game)
    for n in (0, 1):
        if f"films{n + 1}" in parts: films(game, n, sheet)
    if "pictures" in parts: pictures(game, sheet or "field.png")
    if "deck" in parts: deck(rom, save, sheet)
    sys.exit(check.failed)


if __name__ == "__main__":
    main()
