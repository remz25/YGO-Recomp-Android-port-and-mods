#!/usr/bin/env python3
"""Tests of the opening (hack/opening.c), played in mGBA from the moment the console is switched on.

    python3 worldwide/test_opening.py expanded.gba campaign.sav [name ...] [--before build_without_it.gba] [--pictures folder]

With --before the campaign is also compared with that build: the same screen after Continue and after New Game, the same save.
"""
import os, sys
import test_wwe as T
from PIL import Image

LOGOS, TITLE, DAY = 0x8000765, 0x8000F65, 0x800D541
MODE, STEP, INNER, CHOSEN = 0x03000450, 0x030048B8, 0x03004898, 0x02014F7E
HERE = os.path.dirname(os.path.abspath(__file__))
results = []
def check(what, ok, more=""): results.append(bool(ok)); print("PASS" if ok else "FAIL", what, "" if ok else more, flush=True)


class Boot(T.Game):
    """Switched on, no key pressed."""
    quiet = True
    def __init__(self, chip, rom=None): T.ROM = rom or ROM; super().__init__(chip=chip); self.quiet = False
    def opening(self): return not self.quiet and super().opening()
    def run(self, n=1, *k):
        if not self.quiet: super().run(n, *k)
    def mode(self): return "map" if self.quiet else super().mode()
    def image(self):
        d, w, h, p = self.picture
        return Image.frombuffer("RGB", (w, h), d, "raw", *(("BGRX", p, 1) if self.format == 1 else ("BGR;16", p, 1))).copy()
    def where(self): return self.u32(MODE), self.u8(STEP), self.u8(INNER)
    def wait(self, f, n=600):
        for i in range(n):
            if f(): return i + 1
            self.run()
        return 0
    def thanks(self): return self.wait(lambda: self.where() == (LOGOS, 1, 3))
    def start(self): self.thanks(); self.press("a", 0); return self.wait(lambda: self.where() == (TITLE, 3, 0))
    def menu(self): self.start(); self.press("start", 10); return self.where() == (TITLE, 3, 1)
    def to(self, mode): return self.wait(lambda: self.u32(MODE) == mode)
    def screen(self):                                               # what is seen now against a page: how many pixels differ by more than the hardware's rounding
        a = self.image().tobytes(); out = {}
        for n in ("tribute", "title", "menu"):
            im = Image.open(os.path.join(HERE, "opening", n + ".png")); ink = im.tobytes(); b = im.convert("RGB").tobytes()
            out[n] = sum(ink[i] < 240 and any(abs(a[3 * i + k] - b[3 * i + k]) > 8 for k in range(3)) for i in range(240 * 160))
        return out


NEW = b"\xff" * 0x8000
def thanks():
    g = Boot(BASE); seen = set()
    n = g.wait(lambda: seen.add((g.where()[:2], g.u16(0x4000000))) or g.where() == (LOGOS, 1, 3))
    check(f"the thanks come first, with nothing before them (complete after {n} pictures)", 0 < n < 200 and all(w[0] in (0, LOGOS) and w[1] < 2 for w, _ in seen), seen)
    check("its picture is shown whole, pixel by pixel", g.screen()["tribute"] == 0, g.screen())
    was = g.where(); g.shot(); g.run(1200); check("it stays until a key is pressed", g.where() == was)
    for k in ("start", "b", "select", "up", "down", "left", "right", "l", "r"): g.press(k, 20)
    check("no other key than A goes on", g.where() == was, g.where())
    g.press("a", 0); check("A goes on to the title", g.wait(lambda: g.where() == (TITLE, 3, 0)) and not g.run(5) and g.screen()["title"] == 0, g.where()); g.shot()

def early():
    g = Boot(BASE); g.wait(lambda: g.where() == (LOGOS, 1, 1)); g.run(300, "a")
    check("A held since the console was switched on does nothing", g.where() == (LOGOS, 1, 3), g.where())
    g.run(5); g.press("a", 0); check("let go and pressed again it goes on", g.to(TITLE))
    g = Boot(BASE); n = 0
    while g.where() != (LOGOS, 1, 3) and n < 200: g.run(1, *("a",) * (n % 2)); n += 1
    check("A hammered while the thanks appear does not skip them", g.where() == (LOGOS, 1, 3) and n > 120, (g.where(), n))
    for i in range(500): g.run(1, *("a",) * (i // 2 % 2))
    check("A hammered through the thanks stops at Press Start", g.where() == (TITLE, 3, 0), g.where())
    for i in range(200): g.run(1, *("start",) * (i // 2 % 2))
    check("Start hammered at the title stops at the choice", g.where() == (TITLE, 3, 1), g.where())
    g = Boot(BASE); g.thanks(); g.run(300, "a", "start"); check("A and Start held together: only to the title", g.where() == (TITLE, 3, 0), g.where())

def title():
    g = Boot(BASE); g.start(); g.run(600); was = g.where()
    check("the title waits", was == (TITLE, 3, 0))
    for k in ("a", "b", "select", "left", "right"): g.press(k, 15)
    check("only Start goes on", g.where() == was)
    g.press("start", 10); check("Start shows New Game and Continue over the same picture", g.where() == (TITLE, 3, 1) and g.screen()["menu"] == 0, g.screen()); g.shot()
    on = lambda: g.u8(CHOSEN) & 3
    check("with a save Continue is chosen", on() == 3); g.press("left", 8); check("Left: New Game", on() == 1); g.press("left", 8); check("Left again: still New Game", on() == 1); g.press("right", 8); check("Right: Continue", on() == 3)
    g.press("b", 10); check("B goes back to Press Start", g.where() == was and g.screen()["title"] == 0); g.press("start", 10)
    save = g.chip(); g.press("a", 0); check("A goes on with the campaign", g.to(DAY) and not g.run(200) and g.map(), g.where()); g.shot()
    check("day, points and cards are those of the save", g.day() == T.struct.unpack_from("<H", BASE, 0x2150)[0] and g.cards() == cards(BASE) and g.chip()[:0x2150] == save[:0x2150], (g.day(), g.cards(), cards(BASE)))
def cards(x): return sum((t & 1023) + (t >> 10 & 3) + (t >> 12 & 3) + (t >> 14 & 3) for (t,) in T.struct.iter_unpack("<I", x[12:8 + 4 * 1160]))

def new_game():
    for what, chip in (("no save", NEW), ("a damaged save", BASE[:0x300] + bytes([BASE[0x300] ^ 0x55]) + BASE[0x301:])):
        g = Boot(chip); check(f"{what}: New Game is chosen", g.menu() and g.u8(CHOSEN) & 3 == 0, g.u8(CHOSEN)); g.shot()
        g.press("right", 8); check(f"{what}: Continue cannot be chosen", g.u8(CHOSEN) & 3 == 0)
        g.press("a", 0); check(f"{what}: a campaign begins with the announcer", g.wait(lambda: g.where()[:2] == (TITLE, 6)) and not g.run(200)); g.shot()
        ok = g.until(lambda: g.u32(MODE) == DAY, "a", 400, 12); g.run(200)
        check(f"{what}: deck chosen, the first day begins", ok and g.day() == 0 and g.u16(T.SAVE + 0x20C8) >= 40, (g.where(), g.day())); g.shot()
        chip2 = g.chip(); h = Boot(chip2); check(f"{what}: switched off and on, it can be continued", h.menu() and h.u8(CHOSEN) & 3 == 3 and not h.press("a", 0) and h.to(DAY), h.where())

def warning():
    g = Boot(BASE); g.menu(); g.press("left", 8); g.press("a", 0)
    check("New Game with a save: the game's own warning", g.wait(lambda: g.where() == (TITLE, 5, 3)), g.where()); g.run(30); g.shot()
    save = g.chip(); g.press("b", 0); check("B: back to the title, whole", g.wait(lambda: g.where() == (TITLE, 3, 0)) and not g.run(5) and g.screen()["title"] == 0, (g.where(), g.screen())); g.shot()
    check("and the save is as before", g.chip() == save and save[:0x21E0] == BASE[:0x21E0])
    g.press("start", 10); check("Continue can still be chosen", g.u8(CHOSEN) & 1); g.press("left", 8); g.press("a", 0); g.wait(lambda: g.where() == (TITLE, 5, 3)); g.run(30); g.press("start", 0)
    check("Start: the new campaign begins", g.wait(lambda: g.where()[:2] == (TITLE, 6)) and not g.run(150), g.where()); g.shot()

def reset():                                                         # the game itself has no keys for this: the console's or emulator's reset
    g = Boot(BASE); g.menu(); g.press("a", 0); g.to(DAY); g.map(); g.run(60); g.core.retro_reset(); ok = g.wait(lambda: g.where() == (LOGOS, 1, 3))
    check("reset in the campaign: the thanks again", ok and g.screen()["tribute"] == 0, g.where())
    g.press("a", 0); g.wait(lambda: g.where() == (TITLE, 3, 0)); g.press("start", 10); g.press("a", 0); check("and the campaign goes on", g.to(DAY) and not g.run(200) and g.map() and g.cards() == cards(BASE))

def before():
    """The build without the opening, brought to the same place: screen, video registers and save must be the same."""
    for what, chip in (("Continue", BASE), ("New Game", NEW)):
        out = []
        for rom in (OLD, ROM):
            g = Boot(chip, rom)
            if rom is ROM: g.menu()
            else: g.wait(lambda: g.where() == (TITLE, 3, 0), 1200)
            g.press("a", 0); g.wait(lambda: g.u32(MODE) == DAY or g.where()[:2] == (TITLE, 6)); shots = []
            for t in range(60): g.run(4); shots.append(g.image().tobytes())
            g.run(300); out.append((shots, [g.u16(0x4000000 + r) for r in (0, 8, 10, 12, 14, 0x20, 0x26, 0x48, 0x4A)], g.chip(), g.image()))
        a, b = out; T.Game.pictures += [a[3], b[3]]
        same = max(sum(x == y for x, y in zip(a[0][max(0, s):], b[0][max(0, -s):])) for s in range(-3, 4))
        check(f"{what}: afterwards screen by screen as in the build before", same >= 50 or what == "Continue" and same >= 10, same)
        check(f"{what}: video registers and save too", a[1:3] == b[1:3], [i for i in range(0x8000) if a[2][i] != b[2][i]][:9] or (a[1], b[1]))


if __name__ == "__main__":
    args = sys.argv[1:]; OLD = None
    for option in ("--before", "--pictures"):
        if option in args:
            i = args.index(option); v = args[i + 1]; del args[i:i + 2]
            if option == "--before": OLD = open(v, "rb").read()
            else: T.FOLDER = v
    ROM, BASE = open(args[0], "rb").read(), open(args[1], "rb").read().ljust(0x8000, b"\0"); T.ROM, T.BASE = ROM, BASE[:0x21E0]
    if not hasattr(T, "FOLDER"): T.FOLDER = None
    for name in args[2:] or ["thanks", "early", "title", "new_game", "warning", "reset"] + ["before"] * bool(OLD):
        T.Game.pictures = []; globals()[name](); T.Game.sheet(Boot.live, "opening_" + name, 6)
    print(sum(results), "of", len(results), "passed"); sys.exit(not all(results))
