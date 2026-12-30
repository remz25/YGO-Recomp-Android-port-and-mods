#!/usr/bin/env python3
"""Tests of the card animations in the ROM that make_wwe.py makes: real duels in mGBA.

    python3 worldwide/test_animations.py expanded.gba campaign.sav [part ...] [--pictures folder]
"""
import struct, sys
import test_wwe as T
import test_converge as V
from test_converge import check, zone, pile, in_pile, on_field, points, to, quiet, HAND, DECK, GRAVE

FX = 0x02030000 + 48 * 256 + 9 * 1024 + 2 * 16 * 64                 # Effect in ../gba/effect_state.h, behind the rest of State in hack/pictures.c
SOUND = 0x0202E10C
LIST = 'list'
BODY = 1                                                            # an ordinary monster
number = {}
on = lambda g: g.u8(FX) == 1
film = lambda g: g.u32(FX + 28)


def names():
    for n in range(1086, 0, -1): number[T.ROM[V.NAMES + 64 * n:][:64].split(b"\0")[0].decode("latin1").strip()] = n


def watch(g, start, targets=(), stop=False, every=12, limit=1500):
    """Answers questions with A and puts the cursor on the targets until the effect is over. -> frames the animation ran, films seen"""
    seen, films, wait, still, asked, targets = 0, [], 0, 0, False, list(targets); start()
    for t in range(limit):
        if on(g):
            seen += 1; wait = 20; still = 0
            if film(g) not in films: films.append(film(g))
            if seen % every == every // 2: g.shot()
            if stop and seen == 10: g.press("b", 1); seen += 4
        elif wait: wait -= 1
        elif V.message(g): still = 0; asked = True; g.press("a", 24)
        elif V.resolving(g) and g.u8(V.STEP) in (0, 0x7F, 0x7C) and targets and still > 40 and (asked or g.u8(V.STEP)):
            still = 0; at = targets.pop(0)
            if at == LIST: g.press("right", 14)                      # a card of a list: "select", not "card view"
            else: to(g, *at)
            g.press("a", 20)
        elif V.resolving(g) and g.u8(V.STEP) == 0x7E: still = 0; g.press("right", 14); g.press("a", 20)
        else:
            still += 1
            if still > 220 and not V.busy(g) or still > 400: break
        g.run(1)
    return seen, films


def length(g, card, other=0):
    """Frames its film has, from the ROM; Raigeki has none."""
    if card == "Raigeki": return 50
    at = struct.unpack_from("<I", T.ROM, 0x100000C)[0] - 0x8000000
    while True:
        e = struct.unpack_from("<I2H4I", T.ROM, at)
        if e[1] == struct.unpack_from("<H", T.ROM, 0xC01400 + 2 * number[card])[0]: return struct.unpack_from("<H", T.ROM, struct.unpack_from("<I", T.ROM, 0x100000C)[0] - 0x8000000 + e[3 + other])[0]
        at += 24


def play(g):                                                        # the only card of the hand, by the menu
    to(g, 0, 11, 0); g.press("a", 60); g.press("right", 15); g.press("right", 15); g.press("a", 2)
def turn_up(g):                                                     # the player's set card in the first zone
    to(g, 0, 5, 0); g.press("a", 60); g.press("right", 15); g.press("a", 2)
def summon(g):                                                      # the only card of the hand
    play(g)


def ready(g):                                                       # set cards lie there since an earlier turn
    for p in (0, 1):
        for z in range(5, 10):
            if on_field(g, p)[z] and on_field(g, p)[z] not in (1000, 1001): g.write(zone(p, z) + 4, bytes(0x8D) + b"\7")


def screen(g):
    """Once the camera stands still: the pictures of two seconds (the hand and the phase's letter move), all colours, the sprites' tiles."""
    to(g, 0, 0, 0); g.run(120); seen = set()
    for _ in range(400): g.run(1); seen.add(g.picture[0])
    return seen, g.read(0x05000000, 0x400), g.read(0x06010000, 0x8000)


same = lambda a, b: bool(a[0] & b[0]) and a[1:] == b[1:]           # they do not begin at the same moment of the blinking


def case(d, card, start, after, other=0, targets=(), look=True, **field):
    """The animation is shown to its end, the effect happens; skipped with B it is the same, and the same is on the screen in the end."""
    ends = []
    for stop in (False, True):
        g = d.case(**field); ready(g); g.run(30)
        first = len(g.pictures)
        n, films = watch(g, lambda: start(g), targets, stop)
        if stop: del g.pictures[first:]
        g.run(60); ends.append((screen(g), after(g), n, len(films)))
    (a, ok, n, k), (b, ok2, m, k2) = ends
    want = length(g, card, other)
    check(f"{card}{' of the computer' if other else ''}: shown to its end, then the effect happens", k == 1 and want <= n <= want + 2 and ok, (n, want, k, ok))
    check(f"{card}{' of the computer' if other else ''}: B ends it, the effect happens, the screen is the same afterwards", k2 == 1 and m < 20 and ok2 and same(a, b), (m, k2, ok2, len(a[0] & b[0]), a[1] == b[1], a[2] == b[2]))


HERE, THERE = [1, 7], [1, 7, 143]
gone = lambda g, p, zones=range(5): not any(on_field(g, p)[z] for z in zones)
sheet = lambda d, n: d.g.sheet("animations_" + n, 6)


def field_cards():
    d = V.Duel(); N = number; hand = lambda c: dict(hand=[N[c]], deck=[1] * 30)
    case(d, "Raigeki", play, lambda g: gone(g, 1) and on_field(g, 0)[:2] == HERE, mine=HERE, theirs=THERE, **hand("Raigeki"))
    case(d, "Dark Hole", play, lambda g: gone(g, 0) and gone(g, 1), mine=HERE, theirs=THERE, **hand("Dark Hole"))
    case(d, "Heavy Storm", play, lambda g: gone(g, 0, range(5, 10)) and gone(g, 1, range(5, 10)) and on_field(g, 1)[:3] == THERE, mine=HERE, theirs=THERE, my_spells=[-1000], their_spells=[-1000, -1001], **hand("Heavy Storm"))
    case(d, "Harpie's Feather Duster", play, lambda g: gone(g, 1, range(5, 10)) and on_field(g, 0)[5], my_spells=[-1000], their_spells=[-1000, -1001], **hand("Harpie's Feather Duster"))
    sheet(d, "field")


def hand_cards():
    d = V.Duel(); N = number; hand = lambda c: dict(hand=[N[c]], deck=[1] * 30)
    case(d, "Pot of Greed", play, lambda g: in_pile(g, 0, HAND) == [1, 1], **hand("Pot of Greed"))
    case(d, "Graceful Charity", play, lambda g: len(in_pile(g, 0, DECK)) == 27, targets=[(0, 11, 0)] * 4, **hand("Graceful Charity"))
    case(d, "Swords of Revealing Light", play, lambda g: on_field(g, 0)[5] == N["Swords of Revealing Light"], theirs=[-BODY], **hand("Swords of Revealing Light"))
    case(d, "Monster Reborn", play, lambda g: BODY in on_field(g, 0)[:5], targets=[LIST], grave=[BODY], **hand("Monster Reborn"))
    sheet(d, "hand")


def burn():
    d = V.Duel(); N = number
    for c in ("Sparks", "Hinotama", "Final Flame", "Ookazi", "Tremendous Fire", "Raimei"):
        case(d, c, play, lambda g: points(g, 1) < 8000, hand=[N[c]], deck=[1] * 30)
    sheet(d, "burn")


def targets():
    d = V.Duel(); N = number; hand = lambda c: dict(hand=[N[c]], deck=[1] * 30)
    case(d, "Mystical Space Typhoon", play, lambda g: not on_field(g, 1)[6] and on_field(g, 1)[5], targets=[(1, 5, 1)], their_spells=[-1000, -1001], **hand("Mystical Space Typhoon"))
    case(d, "Change of Heart", play, lambda g: 7 in on_field(g, 0)[:5] and not on_field(g, 1)[1], targets=[(1, 0, 1)], theirs=THERE, **hand("Change of Heart"))
    case(d, "Premature Burial", play, lambda g: BODY in on_field(g, 0)[:5] and points(g, 0) == 7200, targets=[LIST], grave=[BODY], **hand("Premature Burial"))
    case(d, "Call Of The Haunted", turn_up, lambda g: BODY in on_field(g, 0)[:5], targets=[LIST], grave=[BODY], my_spells=[-N["Call Of The Haunted"]], deck=[1] * 30)
    case(d, "Bell of Destruction", turn_up, lambda g: not on_field(g, 1)[1] and points(g, 0) < 8000 and points(g, 1) < 8000, targets=[(1, 0, 1)], theirs=THERE, my_spells=[-N["Bell of Destruction"]], deck=[1] * 30)
    sheet(d, "targets")


def traps_summon():                                                 # the computer answers a summon
    d = V.Duel(); N = number; strong = next(n for n in V.cards(1, level=4, atk=1500))
    for c, after in (("Trap Hole", lambda g: gone(g, 0)), ("Torrential Tribute", lambda g: gone(g, 0) and gone(g, 1))):
        case(d, c, summon, after, other=1, hand=[strong], theirs=[BODY], their_spells=[-N[c]], deck=[BODY] * 30)
    sheet(d, "traps_summon")


def computer():                                                     # in its own turn
    d = V.Duel(later=True); N = number
    for c in ("Raigeki", "Dark Hole", "Pot of Greed"):
        g = d.case(mine=[143], hand=[]); pile(g, 1, HAND, [N[c]]); pile(g, 1, DECK, [BODY] * 20); g.run(5); seen, films = 0, set(); g.press("b", 60)
        if V.message(g): g.press("down", 12)
        g.press("a", 60)
        for _ in range(1500):
            if on(g) and g.u8(0x020182AC) != 3:                     # not the element of an attack that follows
                seen += 1; films.add(film(g))
                if seen % 12 == 6: g.shot()
            elif V.phase(g)[0] == 0 and seen: break
            if V.message(g) and not on(g): g.press("a", 8)
            else: g.run(1)
        want = length(g, c, 1)
        check(f"{c}: the computer plays it, the animation is shown", len(films) == 1 and want <= seen <= want + 2 and not in_pile(g, 1, HAND).count(N[c]), (seen, want, len(films), in_pile(g, 1, HAND)))
    sheet(d, "computer")


def solemn():                                                       # the player answers the computer's Raigeki: it is negated and shows nothing
    d = V.Duel(later=True); N = number
    for stop in (False, True):
        g = d.case(mine=[143], my_spells=[-N["Solemn Judgment"]], hand=[]); ready(g); pile(g, 1, HAND, [N["Raigeki"]]); pile(g, 1, DECK, [BODY] * 20); g.run(5); seen, films, asked = 0, [], 0; g.press("b", 60)
        if V.message(g): g.press("down", 12)
        g.press("a", 60)
        for t in range(2200):
            if on(g):
                seen += 1
                if film(g) not in films: films.append(film(g))
                if seen % 12 == 6: g.shot()
                if stop and seen == 10: g.press("b", 1); seen += 4
            elif seen and V.phase(g)[0] == 0: break
            if V.phase(g)[0] == 1 and not on(g) and t % 24 == 0:
                if g.u8(V.CHAIN) & 1 and not V.message(g) and not seen: to(g, 0, 5, 0)
                if asked < 8 and t % 72 == 0: g.shot(); asked += 1
                if g.u8(V.MENU) & 3: g.press("right", 12)
                g.press("a", 4)
            g.run(1)
        want = 62 if not stop else 14
        check(f"Solemn Judgment of the player{', ended with B' if stop else ''}: shown alone, Raigeki is negated and shows nothing", len(films) == 1 and want <= seen <= want + 2 and on_field(g, 0)[0] == 143 and points(g, 0) == 4000, (seen, want, films, on_field(g, 0), points(g, 0)))
    sheet(d, "solemn")


def sound():
    """The game's rings of sound samples, once with and once without ours: what lies between must be the sound in the ROM, sample by sample, left and right."""
    import numpy as np
    d = V.Duel(); g = d.g; ring = lambda side: np.frombuffer(g.read(0x03005314 + 800 * side, 704), "i1").astype(int)
    for c in ("Raigeki", "Dark Hole", "Heavy Storm", "Monster Reborn", "Pot of Greed", "Swords of Revealing Light"):
        runs = []
        for silent in (False, True):
            d.case(hand=[number[c]], theirs=[-BODY], their_spells=[-1000] * (c == "Heavy Storm"), grave=[BODY], deck=[BODY] * 30); g.run(30); play(g); run = []
            for i in range(700):
                if len(run) == 130: break
                if on(g) or run:
                    if g.u32(SOUND): begin, end = g.u32(SOUND), g.u32(SOUND + 4)
                    if silent: g.write(SOUND, bytes(4))
                    g.run(1); run.append([(ring(k), g.u16(0x0300530E + 4 * k), g.u32(SOUND + 8 + 4 * k)) for k in (0, 1)])
                elif V.message(g): g.press("a", 4)
                elif V.resolving(g) and not g.u8(V.STEP) and i % 40 == 39 and c == "Monster Reborn": g.press("right", 14); g.press("a", 4)
                else: g.run(1)
            runs.append(run)
        ours = np.frombuffer(T.ROM[begin - 0x8000000:end - 0x8000000], "i1").astype(int); right = wrong = 0; before = [0, 0]
        for a, b in zip(*runs):
            for k in (0, 1):
                (with_, now, played_), (without, now2, _) = a[k], b[k]
                n = played_ - before[k]; before[k] = played_
                if now != now2 or not 0 < n <= 400 or played_ >= len(ours): continue            # the last piece is shorter
                at = (now - n + np.arange(n)) % 704
                want = np.clip(without[at] + ours[played_ - n:played_], -128, 127); same = int((want == with_[at]).sum()); right += same; wrong += n - same
        check(f"{c}: its sound is added to the game's, left and right", right > 1.7 * len(ours) and wrong == 0, (right, wrong, len(ours)))
        check(f"{c}: and comes to its end", max(before) == len(ours), (before, len(ours)))


def traps_attack():                                                 # the computer answers an attack
    d = V.Duel(later=True); N = number; strong = next(n for n in V.cards(1, level=4, atk=1500))
    def attack(g):
        if V.phase(g)[1] != 3: g.press("b", 60); g.press("a", 90); g.until(lambda: V.phase(g)[1] == 3, times=20); g.run(60)
        to(g, 0, 0, 0); g.press("a", 40); g.press("right", 16); g.press("a", 80); g.until(lambda: not V.message(g), times=6, wait=40); to(g, 1, 0, 0); g.press("a", 2)
    for c, after in (("Mirror Force", lambda g: gone(g, 0)), ("Magic Cylinder", lambda g: points(g, 0) == 8000 - V.atk(strong))):
        case(d, c, attack, after, other=1, mine=[strong], theirs=[BODY], their_spells=[-N[c]], deck=[BODY] * 30)
    sheet(d, "traps_attack")


PARTS = dict(solemn=solemn, computer=computer, sound=sound, traps_summon=traps_summon, traps_attack=traps_attack, field_cards=field_cards, hand_cards=hand_cards, burn=burn, targets=targets)
if __name__ == "__main__":
    a = sys.argv[1:]
    if "--pictures" in a: i = a.index("--pictures"); T.FOLDER = a[i + 1]; del a[i:i + 2]
    else: T.FOLDER = None
    T.ROM, T.BASE = open(a[0], "rb").read(), open(a[1], "rb").read()[:0x21E0]
    for n in a[2:] or PARTS:
        print(n, flush=True); names(); PARTS[n]()
    print("all passed" if not T.failed else f"{T.failed} failed"); sys.exit(bool(T.failed))
