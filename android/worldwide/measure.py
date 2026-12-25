#!/usr/bin/env python3
"""Plays whole duels against the computer with simple rules and counts the victories, to compare opponents with each other.

usage: measure.py <finished .gba> <saved game> <who> [duels] [deck]       who: boss number 1 to 9, or map:<list 1 to 26>;  deck: 0 to 2 (starter_decks.toml), a file with card names,
       or save: the one in the saved game. With that one and map:, <finished .gba> may be the untouched game, to compare with

The rules are those of a careful beginner: draw, play every Spell of a short list, Summon the strongest monster that needs no or a sensible Tribute, Set the Traps, attack only what
is weaker, answer with a Trap when asked. A person plays better. What counts is the difference between two opponents or two versions of a deck, not the number itself.
"""
import os, random, struct, sys, tomllib
import test_wwe as T
from test_wwe import SIDE
from test_converge import *

SET, SUMMON, ACTIVATE = 0x10, 0x20, 0x40
NOW = ["Pot of Greed", "Graceful Charity", "Raigeki", "Dark Hole", "Heavy Storm", "Harpie's Feather Duster", "Monster Reborn", "Change of Heart", "Fissure", "Tribute to The Doomed", "Upstart Goblin"]


def give(g, deck):                                                  # the player's deck in the running game: {number: copies}, Fusion Monsters apart
    main = [c for c, n in deck.items() if kind(c) != 2 or type_(c) > 20 for _ in range(n)]; fusion = [c for c, n in deck.items() if kind(c) == 2 and type_(c) <= 20 for _ in range(n)]
    for c in range(1, 1160): g.write(T.SAVE + 8 + 4 * c, struct.pack("<H", g.u16(T.SAVE + 8 + 4 * c) & 1023))
    for l, at, count, bit in ((main, 0x2008, 0x20C8, 10), (fusion, 0x209E, 0x20CC, 14)):
        for c in set(l): g.write(T.SAVE + 8 + 4 * c, struct.pack("<H", g.u16(T.SAVE + 8 + 4 * c) | l.count(c) << bit))
        g.write(T.SAVE + at, struct.pack("<%dH" % len(l), *l)); g.write(T.SAVE + count, struct.pack("<H", len(l)))


class Player:
    def __init__(self, g): self.g = g; self.now = set(named(*NOW)); self.steps = 0; self.why = ""; self.no = 0
    def over(self): return self.g.u8(0x030048B0) >> 6 or not points(self.g, 0) or not points(self.g, 1)
    def tick(self, key=None, n=12):
        self.steps += 1
        if key: self.g.press(key, n)
        else: self.g.run(n)
    def menu(self, row, z, bit):
        g = self.g; to(g, 0, row, z); g.press("a", 24)
        if not g.u8(MENU) & 3: return False
        m = g.u32(MENU) >> 10 & 0xFFFF
        if not m & bit: g.press("b", 24); return False
        for _ in range(bin(m & bit - 1).count("1")): g.press("right", 12)
        g.press("a", 30); return True
    def settle(self, target=None):
        """Everything the game asks after an action, until it waits for the next one."""
        g = self.g; tried = closed = 0
        for i in range(160):
            if self.over(): return
            if message(g): self.tick("b" if g.u8(MESSAGE) & 0x2C == 8 else "a")        # "Do you wish to activate a card?": No
            elif self.list_(): pass
            elif g.u8(MENU) & 3 or g.u8(STEP) and resolving(g):
                tried += 1
                if target and tried % 3 == 1: to(g, *target)
                elif tried % 3 == 2: to(g, *self.pick())
                self.tick("a", 16) if tried < 40 else self.tick("b", 16)
            elif quiet(g):                                          # that question may wait behind B; if not, B asks about the turn's end, and B closes that
                if closed or phase(g)[0]: return
                closed = 1; self.tick("b", 30)
                if message(g): closed = not g.u8(MESSAGE) & 8 or 2; self.tick("b", 20)
            else: self.tick()
    def list_(self):                                                # a card out of a list: A opens its menu, there Card View comes first
        g = self.g
        if g.u8(MENU) >> 2 == 6 and not g.u8(STEP) and not commands(g): g.press("right", 14); self.tick("a", 40); return True
        if not resolving(g) or g.u8(STEP) not in (0x7D, 0x7E): return False
        self.picked = getattr(self, "picked", 0) + 1; g.press("a", 30)
        if message(g): return True
        g.shot(); g.press("right", 14); self.tick("a", 40)
        if self.picked % 3 == 0: g.press("b", 30); g.press("b", 30)
        return True
    def pick(self):                                                 # something to choose: the opponent's strongest, or one's own weakest monster
        g = self.g; l = [(self.value(1, z), z) for z in range(5) if on_field(g, 1)[z]]
        return (1, 0, max(l)[1]) if l else (0, 0, self.weakest())
    def value(self, p, z):
        g = self.g; c = on_field(g, p)[z]; b = g.read(zone(p, z) + 4, 4)
        return atk(c) if b[2] & 1 == 0 or p == 0 else dfn(c)
    def weakest(self): g = self.g; l = [(atk(c), z) for z, c in enumerate(on_field(g, 0)[:5]) if c]; return min(l)[1] if l else 0

    def main_phase(self):
        g = self.g; done = set()
        for _ in range(12):                                         # Spells
            hand = in_pile(g, 0, HAND); mine = [c for c in on_field(g, 0)[:5] if c]; his = [c for c in on_field(g, 1)[:5] if c]
            for i, c in enumerate(hand):
                if c not in self.now or (c, len(hand)) in done: continue
                n = name(c)
                if n in ("Raigeki", "Fissure", "Tribute to The Doomed", "Change of Heart") and not his or n == "Dark Hole" and len(his) <= len(mine): continue
                if n in ("Heavy Storm", "Harpie's Feather Duster") and not any(on_field(g, 1)[5:10]): continue
                done.add((c, len(hand)))
                if self.menu(11, i, ACTIVATE): g.press("a", 40); self.settle(); break
            else: break
            if self.over(): return
        hand = in_pile(g, 0, HAND); mine = [c for c in on_field(g, 0)[:5] if c]
        best = sorted(((atk(c), dfn(c), i) for i, c in enumerate(hand) if type_(c) <= 20 and (level(c) < 5 or level(c) < 7 and mine and atk(c) > min(map(atk, mine)) + 300 or level(c) >= 7 and len(mine) > 2)), reverse=True)
        threat = max((atk(c) for z, c in enumerate(on_field(g, 1)[:5]) if c), default=0)
        if best and best[0][0] < threat:                            # nothing to win with: the best wall, face-down
            best.sort(key=lambda x: (level(hand[x[2]]) > 4, -x[1]))
        for a, b, i in best[:3]:
            low = level(hand[i]) < 5
            if len(mine) == 5 and low: break
            wall = low and (b > a + 300 or a < threat)
            if self.menu(11, i, SET if wall else SUMMON):
                for z in sorted((z for z, c in enumerate(on_field(g, 0)[:5]) if c), key=lambda z: atk(on_field(g, 0)[z]))[:0 if low else 1 if level(hand[i]) < 7 else 2]: to(g, 0, 0, z); g.press("a", 30)
                for _ in range(10):
                    if hand[i] in on_field(g, 0)[:5] and quiet(g): break
                    free = [z for z in range(5) if not on_field(g, 0)[z]]
                    if free and not message(g): to(g, 0, 0, free[0])
                    g.press("a", 30)
                self.settle(); break
        for _ in range(5):                                          # Traps
            hand = in_pile(g, 0, HAND); l = [i for i, c in enumerate(hand) if type_(c) == 21]; free = [z for z in range(5) if not on_field(g, 0)[5 + z]]
            if not l or not free or not self.menu(11, l[0], SET): break
            to(g, 0, 5, free[0]); g.press("a", 40); self.settle()

    def battle(self):
        g = self.g
        if not any(on_field(g, 0)[:5]): return
        g.press("b", 40); g.press("a", 60)
        if not g.until(lambda: phase(g)[1] == 3, "", 12, 10): self.escape(); return
        g.run(90)
        for z in sorted(range(5), key=lambda z: -atk(on_field(g, 0)[z]) if on_field(g, 0)[z] else 9999):
            c = on_field(g, 0)[z]
            if not c or phase(g) != (0, 3) or self.over(): continue
            b = g.u8(zone(0, z) + 6); his = [(self.value(1, k), k) for k in range(5) if on_field(g, 1)[k]]; can = [x for x in his if x[0] < atk(c)]
            if b & 1 or not b & 2 or his and not can: continue
            to(g, 0, 0, z); g.press("a", 40)
            if g.u8(MENU) & 3 != 1: self.escape(); continue
            if not (g.u32(MENU) >> 10 & 0xFFFF) & ~1: self.escape(); continue
            g.press("right", 16); g.press("a", 40)
            if his: to(g, 1, 0, max(can)[1]); g.press("a", 40)
            g.run(120); self.settle((1, 0, max(can)[1]) if his else None)
        self.escape()
    def escape(self):
        for _ in range(4):
            if not self.g.u8(MENU) & 3: return
            self.g.press("b", 20)

    def turn(self):
        g = self.g
        if os.environ.get("TRACE"): print("   turn", g.u16(TURN), points(g, 0), points(g, 1), [name_of(c)[:12] for c in in_pile(g, 0, HAND)], [name_of(c)[:12] for c in on_field(g, 0) if c], "|", [name_of(c)[:12] for c in on_field(g, 1) if c], self.steps, flush=True); g.shot()
        self.main_phase(); g.shot()
        if self.over(): return
        self.battle()
        if self.over(): return
        for _ in range(8):                                          # "Complete your turn"
            if phase(g)[0] == 1 or self.over(): return
            g.press("b", 40)
            if message(g): g.press("down", 12); g.press("a", 60)
            if phase(g)[0] == 0: self.settle()
    def answer(self):
        g = self.g
        for z in range(5):
            c = on_field(g, 0)[5 + z]
            if c and type_(c) == 21 and self.menu(5, z, ACTIVATE): self.tick("a", 20); return
        self.no = 1
    def play(self, limit=60):
        g = self.g; last = None; stuck = 0
        while not self.over():
            if g.u16(TURN) > limit or self.steps > 9000: self.why = "too long"; return 0
            s = phase(g), g.u16(TURN), points(g, 0), points(g, 1), tuple(on_field(g, 1)), len(in_pile(g, 0, HAND)); stuck = stuck + 1 if s == last else 0; last = s
            if stuck in (60, 61): g.shot()
            if stuck > 200: self.why = f"stuck {phase(g)} {g.read(MESSAGE, 4).hex()} {g.u8(MENU):x} {g.u8(STEP):x} {g.u8(CHAIN):x} {commands(g)}"; g.shot(); return 0
            if phase(g)[0] == 1:
                if message(g):
                    self.tick("b" if stuck > 13 or self.no or g.u8(MESSAGE) & 0x2C == 8 else "a"); self.no = 0        # no, too, if there was nothing to answer with
                    if stuck > 13 and message(g): self.tick("a")
                elif self.list_(): pass
                elif stuck > 20 and stuck % 12 < 4: self.tick("b", 30)          # a menu left open
                elif stuck > 5 and not commands(g) and stuck < 14: self.tick("b", 20) if self.no else self.answer()
                elif stuck > 13 and not commands(g): to(g, 0, 11 if stuck % 24 < 12 else 0, 0) if stuck % 2 else to(g, *self.pick()); self.tick("a", 20)      # something to choose
                else: self.tick()
            elif stuck > 1 and self.list_(): pass
            elif stuck > 3 and not message(g):                      # a list or an open menu
                if stuck % 16 > 11:                                 # out of whatever is open, and once more from the beginning
                    for _ in range(4): self.tick("b", 30)
                    if message(g): g.press("b", 30)
                    if phase(g)[1] == 2 and quiet(g): self.turn()
                elif stuck % 8 < 5: g.press("a", 30); g.press("right", 14); self.tick("a", 40)
                else: g.press("b", 30); self.tick("b", 30)
            elif phase(g)[1] == 2 and quiet(g): self.turn()
            elif message(g) or phase(g)[1] != 0: self.tick("a", 20)
            else: to(g, 0, 13); self.tick("a", 20)
        a, b = points(g, 0), points(g, 1); return 1 if b == 0 and a else 2 if a == 0 and b else g.u8(0x030048B0) >> 6


def deck_of(which):
    numbers = {name_of(n): n for n in range(1159, 0, -1)}
    d = tomllib.load(open(os.path.join(T.HERE, "starter_decks.toml"), "rb"))["deck"][int(which)] if which.isdigit() else tomllib.load(open(which, "rb"))
    return {numbers[c]: n for k in ("monsters", "spells", "traps", "fusion") for c, n in d.get(k, {}).items()}


def main(who, duels=4, which="0"):
    result = [0, 0, 0, 0]; turns = []; notes = []
    for k in range(int(os.environ.get("FROM", 0)), int(duels)):
        if who.startswith("map:"):
            g = T.Game(1); which == "save" or give(g, deck_of(which)); g.map(); g.run(37 * k); chosen = int(who[4:])
            assert g.until(lambda: g.u8(0x030048B8) == 0x1C, "a", 80, 20); g.write(0x030048B0, [g.u8(0x030048B0) & 0xC1 | chosen << 1])
        else:
            g = T.Game(3, blk=dict(pending=int(who), called=1, beaten=(1 << int(who) - 1) - 1)); which == "save" or give(g, deck_of(which)); g.map(); g.run(37 * k); g.overview(); g.item(2)
        if not g.until(g.dueling, "a", 300, 10): result[0] += 1; notes.append("no duel"); continue
        g.run(200); p = Player(g); r = p.play(); result[r] += 1; turns.append(g.u16(TURN)); notes.append(f"{'-WLD'[r]}{g.u16(TURN)}:{points(g, 0)}/{points(g, 1)}{p.why}")
        g.shot(); g.pictures[:] = g.pictures[-4:]; g.sheet(f"measure_{who.replace(':', '')}_{k}")
    print(f"{who:8} won {result[1]} lost {result[2]} other {result[0] + result[3]}  turns {sum(turns) / max(1, len(turns)):.0f}  {' '.join(notes)}", flush=True)


if __name__ == "__main__":
    T.ROM = open(sys.argv[1], "rb").read(); T.BASE = open(sys.argv[2], "rb").read()[:0x21E0]; T.FOLDER = os.environ.get("PICTURES")
    if T.ROM[0xC00000:0xC00010].strip(b"\0\xff") == b"":              # the untouched game
        import test_converge; test_converge.STATS = 0x832B84
    main(*sys.argv[3:])
