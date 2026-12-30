#!/usr/bin/env python3
"""Tests of the elements in the scene of a battle (hack/elements.c, elements.py) in the ROM that make_wwe.py makes: real duels in mGBA.

    python3 worldwide/test_attacks.py expanded.gba campaign.sav [part ...] [--pictures folder]
"""
import struct
import test_wwe as T
from test_converge import *
from test_gods import OBELISK
from test_animations import FX, SOUND, on, film, screen, same

AT = 0x1A16000
NAMES_ = ["Light", "Dark", "Water", "Fire", "Earth", "Wind"]
def entry(k): return [0x8000000 + AT + v for v in struct.unpack_from("<3I", T.ROM, AT + 12 * k)]
def side(g): return struct.unpack("<h", g.read(FX + 36, 2))[0]
def life(g): return points(g, 0), points(g, 1)
def scene(g): return g.u8(0x020182AC), g.u8(0x020182AD)


def watch(g, stop="", hold="", limit=420):
    """-> one entry for each blow: element, side, frames, part of the scene, had it its sound"""
    seen, last = [], False
    for t in range(limit):
        if on(g) and scene(g)[0] == 3:
            if not last: seen.append([next((k for k in range(6) if entry(k)[0] == film(g)), None), side(g), 0, set(), False])
            b = seen[-1]; b[2] += 1; b[3].add(scene(g)[1]); b[4] |= g.u32(SOUND) in range(entry(b[0] or 0)[1], entry(b[0] or 0)[2] + 1); last = True
            if b[2] % 12 == 6: g.shot()
            if stop == "b" and b[2] == 6: g.press("b", 1)
        else: last = False
        if message(g) and t % 20 == 0: g.press("a", 1)
        g.run(1, hold)
    g.run(1); return seen


def attack(d, mine, theirs, up=True, stop="", hold="", defends=False):
    d.case([mine], [theirs if up else -theirs] if theirs else [], hand=[22]); g = d.g
    if defends: g.write(zone(1, 0) + 6, [g.u8(zone(1, 0) + 6) | 1])
    before = life(g); g.press("b", 60); g.press("a", 90); g.until(lambda: phase(g)[1] == 3, times=20); g.run(60)
    to(g, 0, 0, 0); g.press("a", 40); g.press("right", 16); g.press("a", 40 if not theirs else 60)
    if theirs: g.until(lambda: not message(g), times=6, wait=40); to(g, 1, 0, 0); g.press("a", 0)
    seen = watch(g, stop, hold); return seen, (on_field(g, 0)[0], on_field(g, 1)[0]), tuple(a - b for a, b in zip(before, life(g)))


def element(k):
    def part():
        d = Duel(later=True); x = cards(1, atk=1700, attribute=k + 1)[0]; y = cards(1, atk=1000, most=1500)[0]; more = atk(x) - atk(y)
        seen, field, lost = attack(d, x, y); b = (seen or [[None, 0, 0, set(), 0]])[0]
        check(f"{NAMES_[k]}: {name(x)} hits a monster with it, on the right, once", len(seen) == 1 and b[0] == k and b[1] == 52, seen); check("  whole, with its sound, while the card shakes", b[2] >= 42 and b[4] and b[3] <= {1, 2} and 2 in b[3], seen)
        check("  and the battle ends as ever", field == (x, 0) and lost == (0, more), (field, lost))
        seen, field, lost = attack(d, x, 0); b = (seen or [[None, 0, 0, set(), 0]])[0]
        check("  a direct attack too", len(seen) == 1 and b[0] == k and b[1] == 52 and b[2] >= 42 and lost == (0, atk(x)), (seen, lost))
    return part


def computer():
    d = Duel(later=True); g = d.g; x = cards(1, atk=1800, attribute=WATER)[0]; y = cards(1, atk=1000, most=1500)[0]
    for mine in ([y], []):
        d.case(mine, [x], hand=[22], deck=[24] * 9); before = life(g); g.press("b", 60)
        if message(g): g.press("down", 12)
        g.press("a", 60); seen = []
        for _ in range(12):
            seen += watch(g, limit=120)
            if seen: break
        seen += watch(g, limit=600); theirs = [c for c in on_field(g, 1)[:5] if c]
        check("the computer attacks " + ("a monster" if mine else "directly") + ": each of its monsters with its own element, over the left", x in theirs and sorted(s[0] for s in seen) == sorted(attribute(c) - 1 for c in theirs) and all(s[1] == -68 and s[2] >= 42 and s[4] for s in seen), (seen, theirs))
        check("  and it is the usual damage", life(g)[0] == before[0] - sum(map(atk, theirs)) + (atk(y) if mine else 0), (before, life(g), [atk(c) for c in theirs], atk(y)))


def outcomes():
    d = Duel(later=True); a, b = cards(2, atk=1500, most=1500); strong = cards(1, atk=2000)[0]
    for what, x, y, turned, field, lost in (("two that are as strong", a, b, False, (0, 0), (0, 0)), ("a weaker one against a stronger", a, strong, False, (0, strong), (atk(strong) - 1500, 0))):
        seen, f, l = attack(d, x, y, defends=turned); check(f"{what}: one blow, on the target", len(seen) == 1 and seen[0][0] == attribute(x) - 1 and seen[0][1] == 52 and seen[0][2] >= 42, seen); check("  and the usual end", f == field and l == lost, (f, l))
    z = next(c for c in cards(300, few=1) if dfn(c) == 1500 and atk(c) < 1500 and c not in (a, b)); seen, f, l = attack(d, a, z, defends=True)
    check("DEF as high as the ATK: the blow, and nothing happens", len(seen) == 1 and seen[0][2] >= 40 and f == (a, z) and l == (0, 0), (seen, f, l))
    seen, f, l = attack(d, a, z, up=False, defends=True); check("a card that lies face-down", len(seen) == 1 and f == (a, z), (seen, f, l))


def skipped():
    d = Duel(later=True); g = d.g; x = cards(1, atk=1700, attribute=DARK)[0]; y = cards(1, atk=1000, most=1500)[0]; ends = []
    for stop, hold in (("", ""), ("b", ""), ("", "l")):
        seen, f, l = attack(d, x, y, stop=stop, hold=hold); g.run(60); ends.append((screen(g), f, l, seen))
    check("B ends it", len(ends[1][3]) == 1 and ends[1][3][0][2] < 12, ends[1][3]); check("L hurries it", len(ends[2][3]) == 1 and ends[2][3][0][2] < 40, ends[2][3])
    check("in the end it is all the same: field and Life Points", ends[0][1:3] == ends[1][1:3] == ends[2][1:3], [e[1:3] for e in ends]); check("  and the screen", same(ends[0][0], ends[1][0]) and same(ends[0][0], ends[2][0]))


def others():
    d = Duel(later=True); new = {name(n): n for n in range(1, 2047) if 0 < atk(n) and type_(n) <= 24}
    for n, k in ((OBELISK, 0), (new["Red-Eyes Black Metal Dragon"], 1), (new["Blue-Eyes White Dragon"], 0), (new["Dark Magician"], 1)):
        seen, f, l = attack(d, n, 0); check(f"{name(n)}: {NAMES_[k]}", len(seen) == 1 and seen[0][0] == k and l == (0, atk(n)), (seen, l))


PARTS = {n.lower(): element(k) for k, n in enumerate(NAMES_)} | dict(computer=computer, outcomes=outcomes, skipped=skipped, others=others)
if __name__ == "__main__": T.main(__doc__, PARTS)
