#!/usr/bin/env python3
"""Tests of the ROM that make_wwe.py makes, played in mGBA (Debian package libretro-mgba).

    python3 worldwide/test_wwe.py expanded.gba campaign.sav [name ...] [--pictures folder]

The save must hold a campaign on its map with a deck of at least 40 cards; day and points are set by the tests, the file is not changed.
Without a name everything is tested. Duels are ended by setting Life Points; what comes before and after is the game's own doing.
"""
import collections, ctypes as C, os, struct, sys, tomllib
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
KEYS = dict(b=0, select=2, start=3, up=4, down=5, left=6, right=7, a=8, l=10, r=11)
SAVE, OURS, MARK = 0x02011C20, 0x0202E000, 0x58455757
ROOM = OURS + 144                                                    # Room in wwe.c, behind the save block: page, step, after, cursor ...
CURSOR = ROOM + 3
ITEMS = ROOM + 36
SIDE = lambda p: 0x02018FE4 + 0xD64 * p
CORE = os.environ.get("MGBA_CORE", "/usr/lib/x86_64-linux-gnu/libretro/mgba_libretro.so")
CONFIG = tomllib.load(open(os.path.join(HERE, "expanded.toml"), "rb"))
# our save block (Block in wwe.c): name -> place, form
FIELDS = dict(counter=(4, "I"), wins=(9, "B"), pending=(10, "B"), called=(11, "B"), beaten=(12, "H"), round=(14, "B"), playing=(15, "B"), rematch=(16, "B"),
              reward=(17, "B"), reward_from=(18, "B"), first=(19, "B"), card=(20, "5H"), warned=(30, "H"), owned=(32, "I"), times=(36, "16B"), cup_number=(52, "H"),
              cup=(54, "B"), cup_round=(55, "B"), who=(56, "8B"), lot=(64, "8B"), result=(72, "12B"), semi=(84, "2B"), final=(86, "2B"), champion=(88, "B"),
              titles=(89, "B"), notice=(90, "B"), finalist=(92, "2B"), reward_boss=(94, "B"), ladder=(95, "B"), points=(96, "H"), money=(98, "H"),
              victories=(100, "H"), challenges=(102, "H"), sets=(104, "H"), crowns=(106, "B"), mat=(107, "B"), rank=(108, "B"), challenge=(109, "B"), back=(111, "B"), dp=(112, "I"), stock_week=(116, "H"), bought=(118, "H"),
              economy=(120, "B"), wager=(121, "B"), under=(122, "3B"), hidden=(125, "B"), owed_day=(126, "H"), quest=(128, "3B"), told=(131, "B"), taken=(132, "I"), packs_taken=(136, "H"), themed=(138, "H"))
P_WEEK, P_CUP, P_SAY, P_DUEL, P_PACK, P_WARNING, P_BOSSES, P_CITY, P_GOALS, P_CHALLENGES, P_LADDER, P_PLACES, P_SETS, P_MAT, P_BACK, P_QUESTS, P_MERCHANT, P_UNDER, P_ASK, P_DONE, P_GOT, P_QUEST, P_RECORDS, P_NEWS, P_PROFILE, P_TITLES, P_FEATS, P_TRACKS, P_THEMED, P_TRIAL, P_RECIPES, P_RECIPE, P_CONTENT, P_LOAD, P_NAME, P_SURE = range(36)
NONE, OPEN, GROUPS, SEMI, FINAL, OVER, MISSED = range(7)


class Info(C.Structure): _fields_ = [("path", C.c_char_p), ("data", C.c_void_p), ("size", C.c_size_t), ("meta", C.c_char_p)]
class Range(C.Structure): _fields_ = [("flags", C.c_uint64), ("ptr", C.c_void_p)] + [(n, C.c_size_t) for n in ("offset", "start", "select", "off", "len")] + [("space", C.c_char_p)]
class Ranges(C.Structure): _fields_ = [("ranges", C.POINTER(Range)), ("count", C.c_uint)]


def seal(x):
    struct.pack_into("<H", x, 0x21DE, -sum(struct.unpack_from("<%dH" % 0x10EE, x, 0)) & 0xFFFF)
    return x


def block(version=2, **values):                                     # version 1: as builds 0.1 to 0.6 wrote it, without quests
    q = bytearray(144 if version == 2 else 132)
    struct.pack_into("<IIB", q, 0, MARK, 1, version)
    if version == 2: values = {"told": 7, **values}; values["told"] |= values.pop("themed_told", 9) << 3 | values.pop("invited", 1) << 7        # quests, themed duels and the invitation were announced: no speech in between
    for k, v in values.items(): struct.pack_into("<" + FIELDS[k][1], q, FIELDS[k][0], *(v if isinstance(v, (tuple, list)) else (v,)))
    h = 0x1505
    for c in q[:-4]: h = h * 33 + c & 0xFFFFFFFF
    struct.pack_into("<I", q, len(q) - 4, h)
    return bytes(q)


# our second block (Progress in hack/progress.h)
PROGRESS_AT, MORE = 0x2400, dict(counter=(4, "I"), day=(10, "H"), promised=(12, "16H"), promised_feats=(44, "I"), total=(48, "16I"), earned=(112, "I"), milestones=(116, "I"), met=(120, "I"),
    xp=(124, "I"), feats=(128, "I"), feats_told=(132, "I"), titles=(136, "I"), titles_told=(140, "I"), feats_2=(384, "I"), feats_2_told=(388, "I"), paid=(144, "64B"), told=(208, "64B"), packs=(272, "H"), title=(274, "B"), bosses=(275, "B"),
    champion=(276, "B"), quests=(277, "B"), challenges=(278, "B"), quiet=(279, "B"), queue=(280, "64B"), task_from=(344, "3I"), task_week=(356, "H"), tasks=(358, "B"), card_wins=(364, "8B"), card_promised=(372, "8B"))
ALL = 0xFFFFFFFF
# behind each copy of the first block (More in hack/events.h)
BEHIND = dict(counter=(4, "I"), challenges=(8, "I"), trials=(12, "I"), week=(16, "H"), stage=(18, "B"), state=(19, "B"), once=(20, "B"), told=(21, "B"), once_stage=(22, "8B"), cleared=(30, "H"), week_told=(32, "B"), week_was_told=(33, "B"), masters=(34, "B"), masters_told=(35, "B"), finals=(36, "B"), rival_at=(44, "I"), rival=(48, "B"), rival_deck=(49, "B"), won=(50, "7B"), lost=(57, "7B"), hero_won=(64, "B"), hero_lost=(65, "B"), hero_told=(66, "B"))
def behind(**values):                                               # as a rule every event was announced: no speech in between
    c = bytearray(112); struct.pack_into("<2I", c, 0, 0x524F4D57, 1)
    for k, v in {**dict(told=255, week_told=1, week_was_told=1), **values}.items(): struct.pack_into("<" + BEHIND[k][1], c, BEHIND[k][0], *(v if isinstance(v, (tuple, list)) else (v,)))
    struct.pack_into("<I", c, 108, hashed(c[:108])); return bytes(c)
NET = True
NOTHING_LEFT = dict(paid=(255,) * 64, told=(255,) * 64, feats=ALL, feats_told=ALL, titles=ALL, titles_told=ALL, xp=999999, bosses=255, champion=255, quests=255, challenges=255)
def hashed(b):
    h = 0x1505
    for c in b: h = h * 33 + c & 0xFFFFFFFF
    return h
def record(**values):
    """That block with these values; nothing_left: no level, title, feat or milestone is open, so only a duel's own DP come."""
    c = bytearray(512); struct.pack_into("<IIH", c, 0, 0x47504757, 1, 1)
    for k, v in values.items(): struct.pack_into("<" + MORE[k][1], c, MORE[k][0], *(v if isinstance(v, (tuple, list)) else (v,)))
    struct.pack_into("<I", c, 508, hashed(c[:508])); return bytes(c)


class Game:
    live, pictures = None, []                                       # pictures: of the whole test

    def __init__(self, day=0, points=0, blk=None, chip=None, change=None, more=None, events=None):
        """Switched on with a save: a day of the campaign and our block, or a whole save chip."""
        if chip is None:
            x = bytearray(BASE)
            struct.pack_into("<H", x, 0x2150, day); struct.pack_into("<H", x, 0x215C, points)
            if change: change(x)
            chip = bytes(seal(x)[:0x21E0]).ljust(0x2300, b"\0") + ((q := block(**blk)) + (behind(**(events or {})) if len(q) == 144 and events != "none" else b"") if blk is not None else b"")
            chip = chip.ljust(PROGRESS_AT, b"\0") + (record(**NOTHING_LEFT) if more is None else more)
        if Game.live: Game.live.core.retro_unload_game(); Game.live.core.retro_deinit()
        Game.live = self
        self.core = l = C.CDLL(CORE); self.keys = set(); self.memory = {}; self.format = 0; T = C.CFUNCTYPE

        def environment(command, data):
            command &= 0xFFFF
            if command == 10: self.format = C.cast(data, C.POINTER(C.c_uint))[0]; return True
            if command in (9, 31): C.cast(data, C.POINTER(C.c_char_p))[0] = b"/tmp"; return True
            if command == 36:
                m = C.cast(data, C.POINTER(Ranges))[0]
                self.memory = {x.start: (x.ptr + x.offset, x.len) for x in m.ranges[:m.count] if x.ptr}
                return True
            return False

        def video(data, w, h, pitch):
            if data: self.picture = C.string_at(data, pitch * h), w, h, pitch
        self.calls = [T(C.c_bool, C.c_uint, C.c_void_p)(environment), T(None, C.c_void_p, C.c_uint, C.c_uint, C.c_size_t)(video), T(C.c_size_t, C.c_void_p, C.c_size_t)(lambda d, n: n),
                      T(None, C.c_int16, C.c_int16)(lambda a, b: None), T(None)(lambda: None),
                      T(C.c_int16, C.c_uint, C.c_uint, C.c_uint, C.c_uint)(lambda p, d, i, k: int(p == 0 and k in self.keys))]
        for n, f in zip(("environment", "video_refresh", "audio_sample_batch", "audio_sample", "input_poll", "input_state"), self.calls): getattr(l, "retro_set_" + n)(f)
        l.retro_init()
        self.rom = C.create_string_buffer(ROM, len(ROM))
        assert l.retro_load_game(C.byref(Info(b"expanded.gba", C.cast(self.rom, C.c_void_p), len(ROM), None)))
        l.retro_get_memory_data.restype = C.c_void_p
        self.chip_at = l.retro_get_memory_data(0)
        C.memmove(self.chip_at, chip.ljust(0x8000, b"\0"), 0x8000)
        self.run(600)
        if self.opening():                                          # Continue, or New Game without a save; no key more than that
            self.press("a", 0)
            for _ in range(90):
                if self.mode() in ("map", "day", "ours"): break
                self.run()
        for _ in range(12):
            if self.mode() in ("map", "day", "ours"): break
            self.press("start", 30); self.press("a", 30)

    def opening(self):                                              # from the thanks to the choice between New Game and Continue; False: a build without them
        step = lambda: (self.u32(0x03000450), self.u8(0x030048B8), self.u8(0x03004898))
        if step() != (0x8000765, 1, 3): return False
        for key, want in (("a", (0x8000F65, 3, 0)), ("start", (0x8000F65, 3, 1))):
            self.press(key, 0)
            for _ in range(200):
                if step() == want: break
                self.run()
        self.run(10); return True
    def run(self, n=1, *k):
        self.keys = {KEYS[x] for x in k if x}
        for _ in range(n): self.core.retro_run()
    def press(self, k, after=30): self.run(4, k); self.run(after)
    def at(self, a):
        for s, (p, n) in self.memory.items():
            if s <= a < s + n: return p + a - s
        raise KeyError(hex(a))
    def read(self, a, n): return C.string_at(self.at(a), n)
    def write(self, a, b): C.memmove(self.at(a), bytes(b), len(b))
    def u8(self, a): return self.read(a, 1)[0]
    def u16(self, a): return struct.unpack("<H", self.read(a, 2))[0]
    def u32(self, a): return struct.unpack("<I", self.read(a, 4))[0]
    def chip(self): return C.string_at(self.chip_at, 0x8000)
    def shot(self):
        d, w, h, p = self.picture
        self.pictures.append(Image.frombuffer("RGB", (w, h), d, "raw", *(("BGRX", p, 1) if self.format == 1 else ("BGR;16", p, 1))).copy())
    def sheet(self, name, columns=5):
        if not FOLDER or not self.pictures: return
        w = Image.new("RGB", (244 * columns, 164 * -(-len(self.pictures) // columns)))
        for i, x in enumerate(self.pictures): w.paste(x, (i % columns * 244, i // columns * 164))
        w.save(os.path.join(FOLDER, name + ".png"))

    def mode(self):
        m = self.u32(0x03000450)
        return {0x800D541: "day", 0x800D5BD: "map"}.get(m, "ours" if m >> 17 == 0x8D6 >> 1 else hex(m))
    def page(self): return self.u8(ROOM) if self.mode() == "ours" else None
    def on(self, page): return self.page() == page and (page in (P_SAY, P_DUEL, P_PACK) or self.u8(ROOM + 1) == 2)
    def day(self): return self.u16(SAVE + 0x2150)
    def cards(self):
        n = 0
        for (t,) in struct.iter_unpack("<I", self.read(SAVE + 8, 4 * 1197)[4:]): n += (t & 1023) + (t >> 10 & 3) + (t >> 12 & 3) + (t >> 14 & 3)
        return n
    def progress(self, chip=None):
        """The same of the second block. -> None if there is none"""
        q = chip or self.chip(); c = [q[PROGRESS_AT + 512 * i:PROGRESS_AT + 512 * (i + 1)] for i in (0, 1)]
        c = max((x for x in c if struct.unpack_from("<I", x)[0] == 0x47504757 and struct.unpack_from("<I", x, 508)[0] == hashed(x[:508])), key=lambda x: struct.unpack_from("<I", x, 4)[0], default=None)
        if c: return {k: v[0] if len(v) == 1 else v for k, v in ((k, struct.unpack_from("<" + f, c, o)) for k, (o, f) in MORE.items())}
    def block(self, chip=None):
        """What the save chip holds: the newer good copy."""
        q = chip or self.chip()
        c = [q[0x2200 + 0x100 * i:0x2290 + 0x100 * i] for i in (0, 1)]
        c = max((x for x in c if struct.unpack_from("<I", x)[0] == MARK), key=lambda x: struct.unpack_from("<I", x, 4)[0], default=bytes(144))
        r = {k: struct.unpack_from("<" + f, c, o) for k, (o, f) in FIELDS.items()}
        r = {k: v[0] if len(v) == 1 else v for k, v in r.items()}
        r["invited"], r["themed_told"] = r["told"] >> 7, r["told"] >> 3 & 15; r["told"] &= 7
        if NET: r["dp"] -= r["taken"]                               # without what the second block brought, 20 DP for each duel: test_progress.py looks at that
        return r
    def behind(self, chip=None):
        """What lies behind the newer good copy of the block. -> None if it does not belong to it"""
        q = chip or self.chip(); i = max((0, 1), key=lambda i: struct.unpack_from("<2I", q, 0x2200 + 256 * i)[1] if struct.unpack_from("<I", q, 0x2200 + 256 * i)[0] == MARK else 0); c = q[0x2290 + 256 * i:][:112]
        if struct.unpack_from("<I", c)[0] != 0x524F4D57 or struct.unpack_from("<I", c, 108)[0] != hashed(c[:108]) or c[4:8] != q[0x2204 + 256 * i:][:4]: return None
        return {k: v[0] if len(v) == 1 else v for k, v in ((k, struct.unpack_from("<" + f, c, o)) for k, (o, f) in BEHIND.items())}
    def until(self, f, key="a", times=120, wait=26, snap=0):
        for i in range(times):
            if f(): return True
            if snap and i % snap == 0: self.shot()
            stay = self.page() in (P_WEEK, P_CUP, P_WARNING) or (self.page() or 0) >= P_BOSSES      # A opens a card in a list of cards, B leaves it
            self.press("b" if key == "a" and i % 7 > 3 and not stay else key, wait)
        return bool(f())
    def map(self): return self.until(lambda: self.mode() in ("day", "map") and self.u8(0x030048B8) == 3 and not self.run(30))
    def overview(self): self.map(); self.press("select", 50); return self.until(lambda: self.on(P_WEEK), "", 20)
    def item(self, number):                                        # choose a line of the overview: 1 Championship, 2 boss, 3 beaten bosses
        items = self.read(ITEMS, 6)[:self.u8(ROOM + 7)]
        if number not in items: return False
        for _ in range(items.index(number) - self.u8(CURSOR)): self.press("down", 10)
        self.press("a", 40)
        return True
    def dueling(self): return self.u8(0x03004898) == 2 and self.u8(SIDE(0) + 2) >= 5 and self.u8(SIDE(1) + 2) >= 5 and self.u16(0x020182C0 + 0x808) == 0
    in_duel = False
    def to_duel(self):                                              # until the hands are dealt; the opponents are too strong to dawdle after that
        if not self.in_duel: self.in_duel = self.until(self.dueling, "a", 300, 10) and not self.run(200)
        return self.in_duel
    def end(self, how):
        """The duel running ends: won, lost or drawn."""
        if not self.to_duel(): return False
        self.in_duel = False
        self.shot()
        for p in (0, 1):
            if how != ("lost", "won")[p] and how in ("won", "lost"): continue
            self.write(SIDE(p), b"\0\0")
        if how == "drawn": self.write(SIDE(0), b"\0\0"); self.write(SIDE(1), b"\0\0")
        ok = self.until(lambda: self.u8(0x030048B0) >> 6 or self.mode() == "ours" and self.page() != P_DUEL, "a", 300, 16)
        return ok


failed = []


def check(what, ok, more=""):
    print("  %s  %s%s" % ("PASS" if ok else "FAIL", what, "" if ok else "   <- %s" % (more,)), flush=True)
    if not ok: failed.append(what)


def t_overview():
    g = Game(1)
    check("an old save without our block starts, and the block is made", g.map() and g.block()["counter"] > 0 and g.block()["wins"] == 0)
    x = g.chip()[:0x21E0]
    check("SELECT opens the overview", g.overview()); g.shot()
    g.press("b", 60)
    check("B leads back to the map", g.map()); g.shot()
    check("the game's own save is as before", g.chip()[:0x2150] == x[:0x2150] and g.day() == 1)
    g = Game(9); g.map(); n = g.cards(); g.overview(); g.press("b", 60); g.map()
    check("Tuesday's free cards come once, also with the overview between", n == g.cards() and n > 41, (n, g.cards()))
    g.sheet("overview")


def ordinary(g, how):                                               # a duel against somebody on the map
    g.map()
    return g.until(lambda: g.u8(0x030048B8) == 0x1C and g.u8(0x03004898) >= 1, "a", 60, 30) and g.end(how)


def t_wins():
    for how, w in (("won", 1), ("lost", 0), ("drawn", 0)):
        g = Game(1, blk=dict(wins=0)); ok = ordinary(g, how); g.until(lambda: g.day() == 2, times=60); g.map()
        check(f"an ordinary duel {how}: {w} win counted, the day passes", ok and g.block()["wins"] == w and g.day() == 2, (ok, g.block()["wins"], g.day()))
    g = Game(3, blk=dict(wins=3)); ordinary(g, "won"); g.until(lambda: g.day() == 4, times=60); g.map()
    check("the fourth win calls nobody yet", g.block()["pending"] == 0 and g.block()["wins"] == 4, g.block())
    g = Game(3, blk=dict(wins=5)); ordinary(g, "won")
    ok = g.until(lambda: g.page() == P_SAY, snap=4)
    check("the sixth win calls the first boss", ok and g.block()["pending"] == 1, g.block())
    g.until(lambda: g.on(P_WEEK), snap=4); g.shot()
    check("after the challenge the overview shows", g.on(P_WEEK) and g.block()["called"] == 1)
    g.press("b", 60); g.map(); g.sheet("fourth_win")
    c = g.chip(); g = Game(chip=c)
    check("a boss waits after switching off, and is not announced twice", g.day() == 4 and g.block()["pending"] == 1)
    ordinary(g, "won"); g.until(lambda: g.day() == 5, times=60); g.map()
    check("no second boss while one waits", g.block()["pending"] == 1 and g.block()["wins"] == 6, g.block())
    g = Game(3, blk=dict(wins=3, beaten=0b101)); ordinary(g, "won"); g.until(lambda: g.page() == P_SAY)
    check("later the fourth win calls the next boss, the first one never beaten", g.block()["pending"] == 2, g.block())
    g = Game(3, blk=dict(wins=3, beaten=2 ** 9 - 1, round=8)); ordinary(g, "won"); g.until(lambda: g.page() == P_SAY)
    check("with all beaten they come in turn", g.block()["pending"] == 9 and g.block()["round"] == 0, g.block())


def t_bosses(which=None):
    numbers = {}
    for n in range(1086, 0, -1): numbers[ROM[0x385524 + 64 * n:][:64].split(b"\0")[0].decode("latin1").strip()] = n
    added = tomllib.load(open(os.path.join(HERE, "convergence.toml"), "rb"))
    for n, c in enumerate(added["cards"] + added["spells"] + added["two_material"] + added["others"], 1087): numbers[c] = n
    numbers["Temporal Reversal"] = 1159                                # the last one, behind the Gods and the themed cards
    for i, b in enumerate(CONFIG["boss"]):
        if which and i not in which: continue
        g = Game(10, blk=dict(pending=i + 1, called=1, wins=4)); before = g.cards()
        started = g.overview() and g.item(2) and g.to_duel()
        z = SIDE(1) + 0x28 + 10 * 0x94
        check(f"{b['name']}: {b['field']} lies face-up before the first turn is played", started and g.u16(z) & 0x7FF == numbers[b["field"]] and g.u16(z + 6) & 2, hex(g.u16(z)))
        def has():                                                  # it may have begun: field and Graveyard too
            piles = [x for at, n in ((0x684, 2), (0x7C4, 3), (0x904, 4), (0xA44, 5)) for x in struct.unpack("<%dI" % g.u8(SIDE(1) + n), g.read(SIDE(1) + at, 4 * g.u8(SIDE(1) + n)))]
            return collections.Counter(x & 0x7FF for x in piles + [g.u32(SIDE(1) + 0x28 + 0x94 * k) for k in range(11)] if x & 0x7FF)
        want = collections.Counter({numbers[c]: n for c, n in b["deck"].items()}) + collections.Counter(numbers[c] for c in b["fusion"] + [b["field"]])   # one more lies there from the start
        check("  its deck is complete and nothing else is in it", any(has() == want or g.run(20) for _ in range(12)), (has() - want, want - has()))      # a card may be on its way just now
        g.shot()
        g.end("won"); g.until(lambda: g.page() == P_PACK); r = g.block(); first = r["card"]
        g.until(lambda: g.mode() == "day", "b", 60); g.map()
        s = g.block(); names = {numbers[c] for c in b["theme"]}
        check("  won: 5 cards of the pack, once; beaten, day passed, wins from 0",
              g.cards() == before + 5 and len(set(first)) == 5 and set(first) <= names | {numbers[c] for c in b.get("convergence", [])} and s["beaten"] == 1 << i and s["pending"] == 0 and s["wins"] == 0
              and s["reward"] == 0 and s["times"][i] == 1 and g.day() == 11, (before, g.cards(), first, s, g.day()))
        ours = {numbers[c] for c in b["convergence"]}
        check("  the first victory brings one of its Convergence Monsters", len(ours & set(first)) == 1 and first[0] in ours, first)
        g.sheet(f"boss_{i + 1}")


def t_bosses_1(): t_bosses((0, 1, 2, 3))
def t_bosses_2(): t_bosses((4, 5, 6, 7, 8))


def t_boss_paths():
    for how in ("lost", "drawn"):
        g = Game(10, blk=dict(pending=1, called=1, wins=4)); before = g.cards()
        g.overview(); g.item(2); ok = g.end(how); g.until(lambda: g.day() == 11 and g.mode() == "day"); g.map(); s = g.block()
        check(f"a boss duel {how}: the boss stays, nothing is given, the day passes", ok and s["pending"] == 1 and s["beaten"] == 0 and s["reward"] == 0 and g.cards() == before and g.day() == 11, (s, g.day()))
        check("  and the wins do not call another one", s["wins"] == 4)
    g = Game(10, blk=dict(pending=1, called=1, wins=4)); before = g.cards(); g.overview(); g.item(2); g.to_duel(); c = g.chip()
    check("while dueling the save says so", g.block()["playing"] == 1)
    g = Game(chip=c); g.map(); s = g.block()
    check("switched off in a boss duel: the boss stays, nothing is given, no day passes", s["pending"] == 1 and s["playing"] == 0 and s["reward"] == 0 and g.cards() == before and g.day() == 10, (s, g.day()))
    g.overview(); g.item(2); g.end("won"); c = g.chip(); r = g.block(); g.until(lambda: g.page() == P_SAY, "", 40, 5); c = g.chip()
    check("won: the pack is owed before anything else happens", g.block()["reward"] == 1, g.block())
    drawn = g.block()["card"]
    g = Game(chip=c); g.until(lambda: g.page() == P_PACK, snap=4); a = g.chip(); g.run(60); g.shot()
    check("switched off before the pack: it comes with the next start, the same cards", g.page() == P_PACK and g.block()["card"] == drawn)
    g2 = Game(chip=a); ok = g2.until(lambda: g2.page() == P_PACK)
    check("switched off as it opens: it comes again", ok and g2.cards() == before)
    g2.until(lambda: g2.mode() == "day", "b", 60); c = g2.chip()
    check("  and gives 5 cards", g2.cards() == before + 5, (before, g2.cards()))
    q = bytearray(c); newest = max((0, 1), key=lambda i: struct.unpack_from("<I", c, 0x2204 + 0x100 * i)[0])
    q[0x2200 + 0x100 * newest] = 0                                  # as if switched off after the game's save and before ours
    g = Game(chip=bytes(q)); g.map()
    check("switched off after the cards were saved: not given twice", g.cards() == before + 5 and g.block()["reward"] == 0, (g.cards(), g.block()))
    c = g.chip(); q = bytearray(c); newest = max((0, 1), key=lambda i: struct.unpack_from("<I", c, 0x2204 + 0x100 * i)[0]); q[0x2210 + 0x100 * newest] ^= 0xFF
    g = Game(chip=bytes(q)); g.map(); s = g.block()
    check("a damaged copy of our block: the other one counts", s["beaten"] == 1, s)
    # rematch
    g = Game(10, blk=dict(beaten=1, wins=2, times=[1] + 15 * [0])); before = g.cards(); g.overview(); g.item(3); g.until(lambda: g.on(P_BOSSES), "", 20); g.shot()
    g.press("down", 20); g.press("a", 60)
    check("a boss never beaten cannot be chosen again", g.page() == P_BOSSES)
    g.press("up", 20); g.press("a", 40); ok = g.end("won"); g.until(lambda: g.page() == P_PACK); g.until(lambda: g.mode() == "day", "b", 60); g.map(); s = g.block()
    check("a rematch won: another pack, and the wins for the next boss stay", ok and g.cards() == before + 5 and s["wins"] == 2 and s["times"][0] == 2 and s["first"] == 0, (s, before, g.cards()))
    g.sheet("boss_paths")


def match(g, how):
    g.until(lambda: g.on(P_CUP), "", 40)
    return g.press("a", 40) or g.end(how)


def t_cup():
    g = Game(21, points=0); before = g.cards()
    ok = g.until(lambda: g.page() == P_SAY, "", 40); g.map(); s = g.block()
    check("Sunday of week 4: the Grand Championship is announced", ok and s["cup"] == OPEN and s["cup_number"] == 1 and len(set(s["who"])) == 8 and s["who"][0] == 0, s)
    c = g.chip(); g = Game(chip=c)
    check("  only once, with the same draw", g.map() and g.block()["who"] == s["who"])
    g.overview(); g.shot(); g.item(1); g.until(lambda: g.on(P_CUP), "", 20); g.shot(); g.press("b", 60)
    check("looking does not enter", g.until(lambda: g.on(P_WEEK), "", 20) and g.block()["cup"] == OPEN)
    g.item(1); ok = True
    for i in range(3):
        ok = ok and match(g, "won") and g.until(lambda: g.block()["cup_round"] == i + 1); g.until(lambda: g.on(P_CUP), wait=20); g.run(20); g.shot()
    s = g.block()
    check("three group wins: first of the group, into the semi-final", ok and s["cup"] == SEMI and g.day() == 21, s)
    check("  against the second of the other group", 4 <= s["semi"][0] < 8 and s["semi"][1] == 0)
    match(g, "drawn"); g.until(lambda: g.on(P_CUP), wait=20)
    check("a drawn semi-final is played again", g.block()["cup"] == SEMI and g.block()["semi"] == s["semi"])
    c = g.chip(); g = Game(chip=c); g.overview(); g.item(1); g.until(lambda: g.on(P_CUP), "", 20)
    check("the state survives switching off between the duels", g.block()["cup"] == SEMI)
    match(g, "won"); g.until(lambda: g.on(P_CUP), wait=20); g.shot()
    check("the semi-final won: the final", g.block()["cup"] == FINAL)
    match(g, "won"); g.until(lambda: g.on(P_CUP), wait=20); match(g, "lost"); g.until(lambda: g.on(P_CUP), wait=20); g.shot()
    check("1:1 in the final", g.block()["final"] == (1, 1), g.block())
    match(g, "drawn"); g.until(lambda: g.on(P_CUP), wait=20)
    check("a draw in the final counts for nobody", g.block()["final"] == (1, 1))
    match(g, "won"); g.until(lambda: g.page() == P_PACK, snap=4); s = g.block()
    check("the third duel decides: champion, one title", s["cup"] == OVER and s["champion"] == 0 and s["titles"] == 1, s)
    g.run(100); g.shot(); g.until(lambda: g.mode() == "day", times=30, wait=60, snap=2) or g.until(lambda: g.mode() == "day", "b", 60); g.map(); s = g.block()
    check("the champion chooses a pack: 5 cards; the whole Championship took one day", g.cards() == before + 5 and s["reward"] == 0 and g.day() == 22, (before, g.cards(), s["reward"], g.day()))
    c = g.chip(); g = Game(chip=c); g.overview(); g.shot(); ok = g.item(1); g.until(lambda: g.on(P_CUP), "", 20); g.shot(); g.press("a", 60)
    check("it cannot be entered again that week", ok and g.page() == P_CUP and g.block()["cup"] == OVER and g.cards() == before + 5)
    g.sheet("championship", 6)


def t_cup_lost():
    g = Game(21); before = g.cards(); g.map(); g.overview(); g.item(1)
    for i in range(3): match(g, "lost"); g.until(lambda: g.block()["cup_round"] == i + 1); g.until(lambda: g.on(P_CUP) or g.block()["cup"] == OVER, wait=20)
    g.until(lambda: g.mode() == "day", snap=4); g.map(); s = g.block()
    check("three group losses: out, another duelist is champion, one day passed, no pack", s["cup"] == OVER and s["champion"] != 0 and s["titles"] == 0 and s["reward"] == 0 and g.cards() == before and g.day() == 22, (s, g.day()))
    base = dict(cup_number=1, cup=SEMI, cup_round=3, who=[0, 1, 2, 3, 4, 5, 6, 7], lot=list(range(8)), semi=[5, 0], finalist=[4, 1], result=[1] * 12)
    g = Game(22, blk=base); g.overview(); g.item(1); match(g, "lost"); g.until(lambda: g.mode() == "day"); g.map(); s = g.block()
    check("the semi-final lost: out", s["cup"] == OVER and s["champion"] != 0 and g.day() == 23, s)
    g = Game(22, blk=dict(base, cup=FINAL, finalist=[0, 4], final=[0, 1])); g.overview(); g.item(1); match(g, "lost"); g.until(lambda: g.mode() == "day"); g.map(); s = g.block()
    check("the final lost: no title, no pack", s["cup"] == OVER and s["champion"] == 4 and s["titles"] == 0 and s["reward"] == 0 and g.day() == 23, s)
    g = Game(22, blk=dict(base, cup=GROUPS, cup_round=1)); g.overview(); g.item(1); g.until(lambda: g.on(P_CUP), "", 20); g.press("a", 40); g.to_duel(); c = g.chip()
    g = Game(chip=c); ok = g.until(lambda: g.page() == P_SAY, "", 40); g.run(300); g.shot(); g.until(lambda: g.on(P_CUP), wait=20); g.shot(); s = g.block()
    check("switched off in a duel of the Championship: nothing is decided, the overview comes back", ok and s["cup_round"] == 1 and s["cup"] == GROUPS and s["playing"] == 0, s)
    match(g, "won"); g.until(lambda: g.block()["cup_round"] == 2); s = g.block()
    check("  the duel is played again and counts once", s["cup_round"] == 2 and s["result"][2] == 1, s)
    g = Game(22, blk=dict(base, playing=2)); g.until(lambda: g.page() == P_SAY, "", 40); g.until(lambda: g.on(P_CUP), wait=20); s = g.block()
    check("  in the semi-final: still in it, the day is not over", s["cup"] == SEMI and s["playing"] == 0 and g.day() == 22 and g.on(P_CUP), (s, g.day(), g.mode()))
    g.sheet("championship_lost")


def t_dates():
    for day, number, what in ((20, 0, "Saturday of week 3: nothing"), (49, 2, "week 8"), (77, 3, "week 12"), (161, 0, "week 24, the K.C. Cup's: nothing"), (168, 6, "week 25 instead"), (355, 0, "week 51"), (357, 0, "week 52, the Challenge Cup's: nothing"), (364, 13, "week 53 instead")):
        g = Game(day, blk=dict(cup_number=99)); g.map()
        check(f"{what}", g.block()["cup_number"] == (number or 99), g.block()["cup_number"])
    base = dict(cup_number=1, cup=GROUPS, cup_round=1, who=[0, 1, 2, 3, 4, 5, 6, 7], lot=list(range(8)), result=[1] * 12)
    g = Game(27, blk=base); ok = g.until(lambda: g.page() == P_SAY, "", 40); g.run(300); g.shot(); g.map()
    check("Saturday: a notice that it is the last day", ok and g.block()["notice"] == 1)
    g.until(lambda: g.page() == P_WARNING or g.u8(0x030048B8) == 0x1C, times=30); g.until(lambda: g.on(P_WARNING), "", 10); g.shot()
    check("a duel that day: a warning first", g.on(P_WARNING), g.mode())
    g.press("b", 60)
    check("  B: back to the map, nothing happened", g.map() and g.day() == 27)
    g.until(lambda: g.on(P_WARNING), times=30); g.press("a", 60)
    ok = g.until(lambda: g.u8(0x030048B8) in (0x1C, 0x20), times=40)
    check("  A: on with what was chosen", ok, hex(g.u8(0x030048B8))); g.shot()
    g = Game(28, blk=base); ok = g.until(lambda: g.page() == P_SAY, "", 40); g.map()
    check("not finished in time: over, no softlock", ok and g.block()["cup"] == MISSED and g.day() == 28, g.block())
    g.overview(); g.shot()
    g = Game(49, blk=dict(base, cup=MISSED)); g.map()
    check("the next one comes four weeks later", g.block()["cup"] == OPEN and g.block()["cup_number"] == 2)
    g.sheet("dates")


def t_field():
    """The boss's Field Spell is an ordinary card afterwards."""
    g = Game(10, blk=dict(pending=1, called=1, wins=4)); g.overview(); g.item(2); g.to_duel(); z = SIDE(1) + 0x28 + 10 * 0x94
    first = g.u16(z), g.u8(SIDE(0) + 2), g.u8(SIDE(1) + 2)
    g.write(z, bytes(0x94)); g.run(600)
    for _ in range(60): g.press("a", 16); g.press("b", 8)
    check("gone from its zone, it does not come back", g.u16(z) & 0x7FF == 0 or g.u16(z) & 0x7FF != first[0] & 0x7FF, hex(g.u16(z)))
    g = Game(1, blk=dict()); g.map(); g.until(lambda: g.u8(0x030048B8) == 0x1C and g.u8(0x03004898) >= 1, "a", 60, 30); g.to_duel()
    check("ordinary duels start without one", g.u16(z) == 0, hex(g.u16(z)))


def t_repeats():
    """Later victories: a Convergence Monster now and then, never one the player has."""
    added = tomllib.load(open(os.path.join(HERE, "convergence.toml"), "rb"))
    ours = [1087 + n for n, c in enumerate(added["cards"] + added["spells"] + added["two_material"]) if c in CONFIG["boss"][0]["convergence"]]
    got = []
    for k, have in enumerate((ours[:1], ours, ours[:2], ours[:1], ours, ours[:2], ours, ours[:1])):
        g = Game(10, blk=dict(beaten=1, pending=1, called=1, wins=4))
        g.map(); g.run(7 * k)
        for n in have: g.write(SAVE + 8 + 4 * n, [1])
        g.overview(); g.item(2); g.to_duel(); g.end("won"); g.until(lambda: g.page() == P_PACK); c = g.block()["card"]
        got.append((len(have), [x for x in c if x >= 1087])); check(f"victory {k + 1}, {len(have)} of {len(ours)} owned: 5 different cards, none of those", len(set(c)) == 5 and not set(have) & set(c), c)
    print("   ", got)


def t_old():
    """What the game always had."""
    g = Game(6, blk=dict(wins=1)); g.map()
    ok = g.until(lambda: g.u8(0x030048B8) in (0x1C, 0x20, 0x1D), times=60, snap=5); g.shot()
    check("Saturday's map leads on", ok, hex(g.u8(0x030048B8)))
    for day, points, what in ((81, 0, "Challenge Cup notice week"), (89, 0, "Challenge Cup"), (166, 0, "K.C. Cup"), (56, 0, "Ghouls"), (29, 0, "Target Week")):
        g = Game(day, points, blk=dict(cup_number=99)); ok = g.map(); g.overview(); g.shot(); g.press("b", 60)
        check(f"{what}: the map comes, the overview opens and closes", ok and g.map(), g.mode())
    g.sheet("old_events")


def main(doc, tests):
    global FOLDER, ROM, BASE
    a = sys.argv[1:]
    FOLDER = None
    if "--pictures" in a: i = a.index("--pictures"); FOLDER = a[i + 1]; os.makedirs(FOLDER, exist_ok=True); del a[i:i + 2]
    if len(a) < 2: sys.exit(doc)
    ROM, BASE = open(a[0], "rb").read(), open(a[1], "rb").read()[:0x21E0]
    for n in a[2:] or tests: print(n); Game.pictures.clear(); tests[n]()
    print("%d failed" % len(failed) if failed else "all passed")
    sys.exit(bool(failed))


if __name__ == "__main__":
    main(__doc__, {k[2:]: v for k, v in list(globals().items()) if k.startswith("t_") and k != "t_bosses"})
