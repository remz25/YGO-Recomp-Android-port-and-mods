#!/usr/bin/env python3
"""Tests of Convergence Summoning in the ROM that make_wwe.py makes: real duels in mGBA, played with the game's own menus and keys.

    python3 worldwide/test_converge.py expanded.gba campaign.sav [part ...] [--pictures folder]

Hands, field and piles are laid out in memory; from then on every step is the game's: menu, list, cursor, Tribute, summon, chain. ATK and DEF
are read off the line at the bottom of the screen. Parts: see PARTS at the end.
"""
import ctypes as C, struct, sys
import test_wwe as T
from test_wwe import SIDE, check

CURSOR, FIRST, STATS = 0x0201D4D4, 1087, 0xC00000
MENU, TURN, PHASE, MESSAGE, STEP, CHAIN = 0x0201AB0C, 0x0201AAF0, 0x0201AAF2, 0x0201AB60, 0x02017B20, 0x02017B10
NAMES = 0x385524
OURS = 0x0202E0C0                                                   # Convergence in converge.c
HAND, DECK, GRAVE, FUSION = (0x684, 2), (0x7C4, 3), (0x904, 4), (0xA44, 5)     # cards, count
LIGHT, DARK, WATER, FIRE, EARTH, WIND = range(1, 7)
TYPES = ["", "Dragon", "Zombie", "Fiend", "Pyro", "Sea Serpent", "Rock", "Machine", "Fish", "Dinosaur", "Insect", "Beast", "Beast-Warrior", "Plant", "Aqua", "Warrior",
         "Winged Beast", "Fairy", "Spellcaster", "Thunder", "Reptile", "Trap", "Spell"]
ATTRIBUTE = [FIRE, WATER, EARTH, WIND, LIGHT, DARK]
stat = lambda n: struct.unpack_from("<I", T.ROM, STATS + 4 * n)[0]
atk = lambda n: (stat(n) >> 9 & 511) * 10
dfn = lambda n: (stat(n) & 511) * 10
kind = lambda n: stat(n) >> 18 & 3
type_ = lambda n: stat(n) >> 20 & 31
level = lambda n: stat(n) >> 25 & 15
attribute = lambda n: stat(n) >> 29
name = lambda n: T.ROM[NAMES + 64 * n:NAMES + 64 * n + 64].split(b"\0")[0].decode("latin1").strip()
zone = lambda p, z: 0x0201900C + 0xD64 * p + 0x94 * z


def cards(count, **want):                                           # ordinary monsters without an effect
    r = []
    for n in range(1, FIRST):
        if type_(n) > 20 or kind(n) or atk(n) == 0 and "atk" not in want: continue
        if "type" in want and type_(n) != want["type"] or "attribute" in want and attribute(n) != want["attribute"]: continue
        if "not_type" in want and type_(n) == want["not_type"] or "not_attribute" in want and attribute(n) == want["not_attribute"]: continue
        if level(n) > want.get("level", 12) or level(n) < want.get("least", 1) or atk(n) > want.get("most", 9999) or atk(n) < want.get("atk", 0): continue
        r.append(n)
        if len(r) == count: return r
    if want.get("few"): return r
    raise SystemExit(f"no such cards: {want}")


def lay(g, p, z, card, up=1):
    b = bytearray(0x94)
    struct.pack_into("<I", b, 0, card | p << 12)
    b[4], b[6], b[7] = 1, (2 if up else 1 if type_(card) > 20 else 0), 0x20
    if type_(card) > 20: b[6] = 2 if up else 0
    g.write(zone(p, z), b)
def pile(g, p, where, l): g.write(SIDE(p) + where[1], [len(l)]); g.write(SIDE(p) + where[0], b"".join(struct.pack("<I", c | p << 12) for c in l))
def in_pile(g, p, where): return [x & 0x7FF for x in struct.unpack("<%dI" % g.u8(SIDE(p) + where[1]), g.read(SIDE(p) + where[0], 4 * g.u8(SIDE(p) + where[1])))]
def on_field(g, p): return [g.u32(zone(p, z)) & 0x7FF for z in range(11)]
def points(g, p): return g.u16(SIDE(p))
def to(g, p, row, z=0): g.write(CURSOR, struct.pack("<3I", p, row, z)); g.run(8)
def phase(g): b = g.u8(PHASE); return b >> 1 & 1, b >> 2 & 7
def save(g): n = g.core.retro_serialize_size(); b = C.create_string_buffer(n); g.core.retro_serialize(b, C.c_size_t(n)); return b
def load(g, b): g.core.retro_unserialize(b, C.c_size_t(len(b))); g.run(4)
def message(g): return g.u8(MESSAGE) & 1
def commands(g): return g.u16(0x020182C0 + 0x808)
def resolving(g): return bool(g.u8(CHAIN) & 1 or g.u8(STEP))
def busy(g): return bool(g.u8(MENU) & 3 or commands(g) or message(g) or resolving(g) or g.u8(OURS + 14) or g.u8(OURS + 15))
def quiet(g): return not busy(g) and not g.run(25) and not busy(g) and not g.run(25) and not busy(g)


class Duel:
    """One duel, brought to the player's Main Phase once; each case starts from there."""
    def __init__(self, later=False):
        g = self.g = T.Game(1); g.map(); g.until(g.dueling, "a", 300, 10); g.run(200)
        for _ in range(40):
            if phase(g) == (0, 2): break
            to(g, 0, 13); g.press("a", 40)
        g.run(100)
        for z in range(11): g.write(zone(0, z), bytes(0x94)); g.write(zone(1, z), bytes(0x94))     # the opponent may have begun and set cards
        g.run(10); self.point = save(g)
        if not later: return
        g.press("b", 50); g.press("a", 60)                          # nobody can attack in the first turn: play on to the player's next one
        for _ in range(400):
            if phase(g) == (0, 2) and quiet(g): break
            if phase(g)[0]: g.press("a", 20) if message(g) else g.run(20)
            else: to(g, 0, 13); g.press("a", 40)
        g.press("b", 40); g.press("b", 40)
        for z in range(11): g.write(zone(0, z), bytes(0x94)); g.write(zone(1, z), bytes(0x94))
        for p in (0, 1): g.write(SIDE(p), struct.pack("<H", 8000))
        g.run(10); self.point = save(g)

    def case(self, mine=(), theirs=(), my_spells=(), their_spells=(), fusion=(), grave=(), deck=None, hand=()):
        g = self.g; load(g, self.point)
        for p, monsters, spells in ((0, mine, my_spells), (1, theirs, their_spells)):
            for z, c in enumerate(monsters):
                if c: lay(g, p, z, abs(c), c > 0)
            for z, c in enumerate(spells):
                if c: lay(g, p, 5 + z, abs(c), c > 0)
        pile(g, 0, FUSION, fusion); pile(g, 0, GRAVE, grave); pile(g, 0, HAND, hand)
        if deck is not None: pile(g, 0, DECK, deck)
        g.run(10)
        return g

    def summon(self, zones=(0, 1), index=0):
        """Fusion Deck, Fusion, the card, its materials. -> True when the question is on the screen"""
        g = self.g
        to(g, 0, 12); g.press("a", 40); g.press("right", 16); g.shot(); g.press("a", 60)
        g.press("a", 60)
        for _ in range(index): g.press("down", 14)
        g.shot(); g.press("right", 14); g.press("a", 60); g.press("a", 50)
        for z in zones: to(g, 0, 0, z); g.press("a", 40)
        g.shot()
        return g.u8(OURS + 13) == sum(1 << z for z in zones) and bool(message(g))

    def leave(self):                                                # after a refusal: closes whatever the remaining keys have opened, and nothing more
        for _ in range(10):
            if quiet(self.g): return True
            self.g.press("b", 60)
        return False

    def resolve(self, targets=(), stop=False, answers=()):
        """Answers everything with A, puts the cursor on the targets. stop: B at the second choice."""
        g = self.g; targets, answers = list(targets), list(answers)
        for _ in range(90):
            if quiet(g): return True
            s = g.u8(STEP)
            if message(g):
                if s == 0x7B and answers and not answers.pop(0): g.press("right", 10)
                g.press("a", 30)
            elif resolving(g) and s in (0x7F, 0x7C) and targets: to(g, *targets.pop(0)); g.shot(); g.press("a", 30)
            elif resolving(g) and s == 0x7C and stop: g.press("b", 30)
            elif resolving(g) and s == 0x7E: g.shot(); g.press("right", 14); g.press("a", 30)
            else: g.run(12)
        return False

    def worth(self, p, z):
        """ATK and DEF as the game shows them."""
        g = self.g; to(g, p, 0, z - 1 if z else 1); g.press("right" if (z > 0) == (p == 0) else "left", 40)
        g.shot(); return read_numbers(g.pictures[-1])


GLYPHS = {}
def cells(picture, line):                                           # the four digits of ATK (0) or DEF (1): which pixels are bright
    y = 144 + 8 * line
    return [tuple(max(picture.getpixel((x + i, y + j))) > 200 for j in range(8) for i in range(8)) for x in range(208, 240, 8)]
def learn(duel):                                                    # the digits, from ordinary monsters whose values are known
    for n in range(1, FIRST):
        if len(GLYPHS) == 11: return
        if type_(n) > 20 or kind(n): continue
        want = ("%4d%4d" % (atk(n), dfn(n)))
        if atk(n) < 1000 or dfn(n) < 1000 or not set(want) - set(GLYPHS.values()): continue
        g = duel.case(mine=[n]); to(g, 0, 0, 1); g.press("left", 40); g.shot(); p = g.pictures.pop()
        for c, digit in zip(cells(p, 0) + cells(p, 1), want): GLYPHS.setdefault(c, digit)
        if len(set(GLYPHS.values())) == 10: return
def read_numbers(picture):
    r = ["".join(GLYPHS.get(c, " " if not any(c) else "?") for c in cells(picture, i)).strip() for i in (0, 1)]
    return tuple(int(x) if x.isdigit() else x for x in r)



def named(*l):
    r = {name(n): n for n in range(FIRST - 1, 0, -1)}
    return [r[x] for x in l]


def bonus(g, p, z):
    """The ATK bonus a monster should have, worked out from the texts of the cards."""
    f, c, grave = on_field(g, p)[:5], on_field(g, p)[z], in_pile(g, p, GRAVE)
    face = [x if x and g.u8(zone(p, i) + 6) & 2 else 0 for i, x in enumerate(f)]
    others = [x for i, x in enumerate(face) if x and i != z]
    t = type_(c); of_type = sum(type_(x) == t for x in others); b = 0
    if FIRST <= c < FIRST + 6: b = 500 * sum(attribute(x) == attribute(c) and type_(x) < 21 for x in others)
    elif c >= FIRST:
        in_grave = sum(type_(x) == t for x in grave); word = TYPES[t]; turn, ph = phase(g)
        b = {"Dragon": 300 * of_type, "Beast": 400 * of_type, "Sea Serpent": 400 * of_type, "Machine": 500 * (of_type > 0), "Zombie": 300 * in_grave, "Pyro": 300 * in_grave,
             "Fish": 400 * in_grave, "Aqua": 300 * sum(attribute(x) == WATER and type_(x) < 21 for x in grave), "Spellcaster": 300 * sum(type_(x) == 22 for x in grave),
             "Winged Beast": 500 * (turn == p and ph == 3)}.get(word, 0)
    for x in others:
        if x >= FIRST + 6 and type_(x) == t: b += {"Fairy": 500, "Insect": 300}.get(TYPES[t], 0)
    return b


def arrivals(part):                                                 # each of the 26: summon it by the menu, answer its effect, look at the outcome
    d = Duel(); learn(d)
    spell = named("Dark Hole", "Raigeki", "Harpie's Feather Duster", "Change of Heart")
    for i in range(26):
        if i % 3 != part: continue
        c, t = FIRST + i, type_(FIRST + i); label = f"{name_of(c)}: "
        want = dict(attribute=attribute(c)) if i < 6 else dict(type=t)
        m = cards(2, least=5 if i < 6 or t not in (2, 8, 10, 13, 14, 19, 20) else 1, **want)
        same = [x for x in cards(9, few=True, level=12 if t == 5 and i > 5 else 4, **want) if x not in m][:1]
        strong, weak = cards(1, atk=2300)[0], cards(1, most=1200, level=4)[0]
        mine, theirs, theirs_s, grave, deck, targets, lp = m + same[:1], [strong, weak], [], [], None, [], [8000, 8000]
        a = "attribute" if i < 6 else TYPES[t]
        if i in (0,): theirs_s = [-spell[0], -spell[1]]
        if a in ("Machine", "Winged Beast", "Fish"): theirs_s = [-spell[0], -spell[1], -spell[2]]
        if i in (1, 5): grave = [same[0], spell[0]]
        if a in ("Dragon", "Beast", "Plant", "Warrior", "Zombie"): grave = [same[0], spell[0]]
        if a == "Spellcaster": grave = spell[:3]
        if a in ("Pyro", "Fish"): grave = [same[0]] if same else [m[0]]
        if a == "Aqua": grave = cards(2, attribute=WATER)
        if i == 2 or a == "Insect": deck = cards(3, level=4, **want) + cards(1, type=1) + spell[:2]
        targets = {0: [(1, 5, 0)], 3: [(1, 0, 0)]}.get(i) or {"Fiend": [(1, 0, 0)], "Rock": [(1, 0, 0)], "Beast-Warrior": [(1, 0, 0)], "Thunder": [(1, 0, 0)], "Reptile": [(1, 0, 0)],
                   "Aqua": [(1, 0, 0), (1, 0, 1)], "Fish": [(1, 0, 0), (1, 5, 1)], "Machine": [(1, 5, 0), (1, 5, 2)], "Winged Beast": [(1, 5, 0), (1, 5, 1)]}.get(a, [])
        if a in ("Sea Serpent", "Dinosaur"): theirs = [strong, weak, -weak]
        g = d.case(mine, theirs, (), theirs_s, [c], grave, deck, hand=())
        asked = d.summon()
        before_h, before_d = g.u8(SIDE(1) + HAND[1]), g.u8(SIDE(0) + DECK[1])
        g.press("a", 60); done = d.resolve(targets)
        mine_, their, gr, hand = on_field(g, 0)[:5], on_field(g, 1), in_pile(g, 0, GRAVE), in_pile(g, 0, HAND)
        ok = asked and done and c in mine_ and not in_pile(g, 0, FUSION) and sum(gr.count(x) for x in set(m)) + sum(mine_.count(x) for x in set(m)) + sum(hand.count(x) for x in set(m)) >= 2
        check(label + "two monsters are Tributed, it leaves the Fusion Deck and stands on the field", ok, (asked, done, mine_, gr, hand))
        gone = [x for x in (theirs[:] + [0] * 5)[:5]]
        e, back = [abs(x) for x in gone], g.u8(SIDE(1) + HAND[1]) - before_h
        es = [abs(x) for x in (theirs_s + [0] * 5)[:5]]
        summoned = sum(1 for x in mine_ if x) - (1 + len(same[:1]))
        exp = dict(e=e, es=es, back=0, summoned=0, hand=0, me=8000, him=8000)
        if i == 0: es[0] = 0
        elif i in (1, 5): exp["hand"] = 1
        elif i == 2: exp["summoned"] = 1
        elif i == 3: e[0] = 0; exp["back"] = 1
        elif i == 4: exp["me"] += 500 * (1 + len(same[:1]))
        elif a in ("Dragon", "Beast", "Plant", "Warrior"): exp["summoned"] = 1
        elif a in ("Zombie", "Insect"): exp["summoned"] = 2
        elif a == "Fiend": e[0] = 0; exp["him"] -= atk(strong) // 2
        elif a in ("Rock", "Beast-Warrior", "Thunder"): e[0] = 0
        elif a == "Pyro": exp["him"] -= 1000
        elif a == "Sea Serpent" or a == "Dinosaur": e[1] = 0
        elif a == "Machine": es[0] = es[2] = 0
        elif a == "Fish": e[0] = es[1] = 0; exp["back"] = 2
        elif a == "Aqua": e[0] = e[1] = 0; exp["back"] = 2
        elif a == "Winged Beast": es[0] = es[1] = 0; exp["back"] = 2
        elif a == "Fairy": exp["me"] += 1500
        elif a == "Spellcaster": exp["hand"] = 2
        elif a == "Reptile": e[0] = 0; exp["back"] = 1
        got = dict(e=their[:5], es=their[5:10], back=back, summoned=summoned, hand=len(hand), me=points(g, 0), him=points(g, 1))
        check(label + "Arrival Effect", got == exp, {k: (got[k], exp[k]) for k in exp if got[k] != exp[k]})
        for z, x in enumerate(mine_):
            if x and g.u8(zone(0, z) + 6) & 2 and (x == c or bonus(g, 0, z)):
                b = bonus(g, 0, z); check(label + f"{name_of(x)} has {atk(x)} + {b} ATK", d.worth(0, z)[0] == atk(x) + b, d.worth(0, z))
        d.g.sheet("arrival_%02d" % i, 5)


def name_of(n):
    import tomllib, os
    return name(n) if n < FIRST else [c for l in ("cards", "spells", "two_material", "others", "gods", "themed", "last_god", "traps", "magician", "kaiba", "joey", "mai", "pegasus", "marik", "bakura", "nameless", "heroes") for c in tomllib.load(open(os.path.join(T.HERE, "convergence.toml"), "rb"))[l]][n - FIRST]


def battle(d, attacker, target):
    """One attack: Attack in the monster's menu, then the target (None: directly). Enters the Battle Phase before the first."""
    g = d.g
    if phase(g)[1] != 3:
        g.press("b", 60); g.press("a", 90)
        if not g.until(lambda: phase(g)[1] == 3, times=20): return False
        g.run(60)
    to(g, 0, 0, attacker); g.press("a", 40); g.press("right", 16); g.shot(); g.press("a", 40)
    if target is not None:
        g.run(40); g.until(lambda: not message(g), times=6, wait=40); to(g, 1, 0, target); g.press("a", 60)
    g.shot(); g.run(260); g.shot()
    return d.resolve()


def rules():                                                        # what must be refused, and that nothing is lost by it
    d = Duel(); learn(d); g = d.g
    fire, warrior = cards(3, attribute=FIRE), cards(2, type=15, not_attribute=FIRE, least=5)
    emperor, general, zombie = FIRST, FIRST + 20, FIRST + 7
    offered = lambda: (to(g, 0, 12), g.press("a", 40), g.u32(0x0201AB0C) >> 10 & 0xFFFF)[2] >> 10 & 1
    same = lambda: (on_field(g, 0)[:5], in_pile(g, 0, FUSION), in_pile(g, 0, GRAVE))
    d.case(fire, fusion=cards(1, type=1)[:0] + [n for n in range(1, FIRST) if kind(n) == 2 and type_(n) < 21][:1]); check("a Fusion Deck without Convergence Monsters: Fusion is not offered", not offered())
    d.case(fire, fusion=[emperor]); check("with one it is offered", offered())
    d.case([fire[0], warrior[0]], fusion=[emperor]); a = same(); check("one FIRE and one other monster: refused", not d.summon() and g.u8(OURS + 13) == 1)
    g.press("b", 60); check("B ends the choice, nothing changed", quiet(g) and same() == a, (same(), a))
    d.case([fire[0], -fire[1]], fusion=[emperor]); check("a face-down monster cannot be Tributed", not d.summon() and g.u8(OURS + 13) == 1)
    d.case(fire[:2], fusion=[emperor]); a = same(); ok = d.summon(); g.press("right", 14); g.press("a", 60); check("NO leads back to the choice", ok and g.u8(OURS + 13) == 0 and same() == a and not message(g))
    for z in (0, 1): to(g, 0, 0, z); g.press("a", 40)
    g.press("a", 60); d.resolve(); check("  and the summon can still be made", emperor in on_field(g, 0), same())
    d.case(warrior, fusion=[general]); ok = d.summon(); g.press("a", 60); d.resolve(); check("a Type summon by the Type alone, whatever the Attributes", ok and general in on_field(g, 0))
    lay(g, 0, 3, fire[0]); lay(g, 0, 4, fire[1]); pile(g, 0, FUSION, [emperor]); a = same()
    again = d.summon((3, 4)); d.leave(); check("only once per turn, Attribute and Type together", not again and same() == a, (same(), a))
    g.write(TURN, struct.pack("<H", g.u16(TURN) + 2)); g.run(10); ok = d.summon((3, 4)); g.press("a", 60); d.resolve(); check("  the next turn it is possible again", ok and emperor in on_field(g, 0), same())
    d.case(fire + cards(2, attribute=FIRE, type=4), fusion=[emperor]); ok = d.summon((3, 1)); g.press("a", 60); d.resolve(); check("a full field: the Tributes make room", ok and on_field(g, 0)[:5].count(emperor) == 1, same())
    d.case(fire[:2], [], fusion=[emperor]); g.write(zone(1, 0), g.read(zone(0, 0), 0x94)); mask = [n for n in range(1, FIRST) if struct.unpack_from("<H", T.ROM, 0xC01400 + 2 * n)[0] == 0x58A][0]
    lay(g, 1, 6, mask); g.run(10); a = same(); check("Mask of Restrict: no Tributes, no Convergence Summon", not d.summon() and d.leave() and same() == a, same())
    d.case(fire[:2], [], fusion=[emperor]); ok = d.summon(); g.press("a", 60); d.resolve(); check("an Arrival Effect without a target ends by itself", ok and emperor in on_field(g, 0) and quiet(g))
    d.case(fire[:2], [cards(1, atk=2300)[0]], fusion=[FIRST + 4]); a = same(); check("materials of another Attribute: refused", not d.summon() and g.u8(OURS + 13) == 0)
    d.case([general] + warrior, [general, emperor], fusion=[emperor]); check("a bonus counts only the own side", d.worth(1, 1) == (2600, 2000), d.worth(1, 1))
    d.case([emperor, fire[0], -fire[1]]); check("  and only face-up monsters", d.worth(0, 0)[0] == 3100, d.worth(0, 0))
    g.sheet("rules", 6)


def battles():
    d = Duel(later=True); learn(d); g = d.g
    weak, strong = cards(1, most=1200, atk=800, level=4)[0], cards(1, atk=3000)[0]
    of = {TYPES[type_(FIRST + 6 + k)]: FIRST + 6 + k for k in range(20)}
    gap = lambda c, plus=0: 8000 - (atk(c) + plus - atk(weak))
    for t in ("Dinosaur", "Thunder"):
        d.case([of[t]], [weak]); ok = battle(d, 0, 0); check(f"{t} boss: 500 damage when it destroys a monster by battle", ok and points(g, 1) == gap(of[t]) - 500, (ok, points(g, 1), gap(of[t])))
    d.case([of["Winged Beast"]], [weak]); ok = battle(d, 0, 0); check("Winged Beast boss: 500 more ATK in the own Battle Phase", ok and points(g, 1) == gap(of["Winged Beast"], 500), points(g, 1))
    d.case([of["Reptile"]], [weak]); ok = battle(d, 0, 0); check("Reptile boss: 500 more ATK after a monster was destroyed", ok and d.worth(0, 0)[0] == atk(of["Reptile"]) + 500, d.worth(0, 0))
    g.write(TURN, struct.pack("<H", g.u16(TURN) + 2)); g.run(10); check("  gone in the next turn", d.worth(0, 0)[0] == atk(of["Reptile"]), d.worth(0, 0))
    rock = cards(1, type=6)[0]
    for more, stays in (([rock], True), ([], False)):
        d.case([of["Rock"]] + more, [strong]); ok = battle(d, 0, 0)
        check(f"Rock boss attacks a stronger monster, {'another Rock' if more else 'no other Rock'}: {'stays' if stays else 'is destroyed'}", ok and (on_field(g, 0)[0] == of["Rock"]) == stays and points(g, 0) == 8000 - (atk(strong) - atk(of["Rock"])), (ok, on_field(g, 0)[:2], points(g, 0)))
    d.case([of["Warrior"]], [weak, weak]); a = battle(d, 0, 0); b = battle(d, 0, 1); check("Warrior boss attacks twice", a and b and on_field(g, 1)[:2] == [0, 0] and points(g, 1) == 2 * gap(of["Warrior"]) - 8000, (a, b, on_field(g, 1)[:2], points(g, 1)))
    lay(g, 1, 2, weak); p = points(g, 1); battle(d, 0, 2); check("  but not three times", on_field(g, 1)[2] == weak and points(g, 1) == p, points(g, 1))
    d.case([of["Dragon"]], [weak, weak]); battle(d, 0, 0); battle(d, 0, 1); check("another boss attacks once", on_field(g, 1)[:2] == [0, weak], on_field(g, 1)[:2])
    d.case([of["Beast-Warrior"]], [weak]); ok = battle(d, 0, 0); check("Beast-Warrior boss: an attack alone gives no 500 ATK", ok and points(g, 1) == gap(of["Beast-Warrior"]) and d.worth(0, 0)[0] == atk(of["Beast-Warrior"]), (points(g, 1), d.worth(0, 0)))
    g.sheet("battles", 6)


def activated():                                                    # the two effects of the Main Phase, and the lists of other cards
    d = Duel(later=True); learn(d); g = d.g
    war, root = FIRST + 17, FIRST + 18
    plants = cards(3, type=13)

    def use(z):                                                     # -> was it offered? Then it is activated
        to(g, 0, 0, z); g.press("a", 40); m = g.u32(0x0201AB0C) >> 10 & 0xFFFF; offered = m & 1 << 6; g.shot()
        if offered:
            for _ in range(bin(m).count("1") - 1): g.press("right", 16)
            g.shot(); g.press("a", 60); d.resolve()
        else: d.leave()
        return bool(offered)
    d.case([war, 0]); ok = use(0); check("Beast-Warrior boss: activated in the menu, 500 more ATK", ok and d.worth(0, 0)[0] == atk(war) + 500, (ok, d.worth(0, 0)))
    check("  only once per turn", not use(0) and d.worth(0, 0)[0] == atk(war) + 500, d.worth(0, 0))
    d.case([root] + plants[:2]); ok = use(0); check("Plant boss: 500 Life Points for each other Plant", ok and points(g, 0) == 9000, (ok, points(g, 0)))
    check("  only once per turn", not use(0) and points(g, 0) == 9000, points(g, 0))
    d.case([root]); check("  not offered without another Plant", not use(0))
    g.press("b", 60); g.sheet("activated", 6)

    # Cyber-Stein: its list has the Fusion Monsters but no Convergence Monster
    stein = [n for n in range(1, FIRST) if struct.unpack_from("<H", T.ROM, 0xC01400 + 2 * n)[0] == 0x1A3][0]
    fusions = [n for n in range(1, FIRST) if kind(n) == 2 and type_(n) < 21][:2]
    d.case([stein], fusion=[war, fusions[0], root, fusions[1]]); ok = use(0)
    check("Cyber-Stein summons a Fusion Monster, never a Convergence Monster", ok and fusions[0] in on_field(g, 0) and in_pile(g, 0, FUSION) == [war, root, fusions[1]], (ok, on_field(g, 0)[:5], in_pile(g, 0, FUSION)))
    d.case([stein], fusion=[war, root]); ok = use(0); d.leave()
    check("  with Convergence Monsters alone it is not offered and costs nothing", not ok and in_pile(g, 0, FUSION) == [war, root] and points(g, 0) == 8000, (ok, points(g, 0), on_field(g, 0)[:5]))
    g.sheet("activated", 6)


def computer_turn(d, first=lambda: 0):                              # ends the player's turn and watches the computer's -> what it did
    g = d.g; turn = g.u16(TURN); seen = []
    g.press("b", 60)
    if message(g): g.press("down", 12) if g.u8(0x0201AB74) or True else 0
    g.press("a", 60)
    for i in range(900):
        if phase(g)[0] == 1:
            f = on_field(g, 1)[:5]
            if not seen or seen[-1] != f: seen.append(f); g.shot()
        elif seen and phase(g) == (0, 2) and quiet(g): return seen
        if message(g): g.press("a", 12)
        elif seen and phase(g)[0] == 0: to(g, 0, 13); g.press("a", 20)          # draw
        else: g.run(12)
    return seen


def computer():
    d = Duel(later=True); learn(d); g = d.g
    fire = cards(2, attribute=FIRE, most=1500, not_type=4)
    for c, m in ((FIRST, fire), (FIRST + 8, cards(2, type=3, most=1500, not_attribute=FIRE)), (FIRST + 17, cards(2, type=12, most=1700))):
        d.case([cards(1, atk=2300)[0]], m); pile(g, 1, FUSION, [c]); g.run(5)
        seen = computer_turn(d); n = [f for f in seen if c in f]
        check(f"the computer summons {name_of(c)}", bool(n) and not in_pile(g, 1, FUSION) and all(x in in_pile(g, 1, GRAVE) for x in m), (seen, in_pile(g, 1, GRAVE)))
        check("  and the duel comes back to the player", phase(g) == (0, 2) and quiet(g), phase(g))
        print("   ", on_field(g, 0)[:5], points(g, 0), points(g, 1))
    big = cards(3, attribute=FIRE, atk=1)
    d.case([], fire); pile(g, 1, FUSION, [FIRST + 6]); seen = computer_turn(d); check("without fitting materials it does not", in_pile(g, 1, FUSION) == [FIRST + 6] and quiet(g), seen)
    g.sheet("computer", 6)


COLLECTION = 1114
def collection(part):                                               # the 15 of the Two-Material Collection, by the menu and by the computer
    d = Duel(later=True); learn(d); g = d.g
    dark_hole, raigeki, mirror = named("Dark Hole", "Raigeki", "Mirror Force")
    for i in range(15):
        if i % 3 != part: continue
        c = COLLECTION + i; a = attribute(c); label = name_of(c) + ": "
        m, other = cards(2, attribute=a, least=5, most=2200), cards(1, not_attribute=a, level=4)[0]
        strong, small, high = cards(1, atk=2900)[0], cards(2, level=4, type=11), cards(1, least=7, type=1)[0]
        grave, deck, hand = [], cards(6, level=4, type=13), []
        if i in (5, 14): grave = [dark_hole, small[0]]
        if i == 8: deck = [high, dark_hole, small[0], high]
        if i == 9: deck = [high, small[0], raigeki, high, small[1]]
        targets = {0: [(1, 5, 0)], 1: [(1, 0, 0)], 3: [(1, 0, 1)], 7: [(1, 5, 1)]}.get(i, [])
        d.case(m + [other], [strong, -small[0]], (), [-raigeki, -mirror], [c], grave, deck, hand)
        asked = d.summon(); before = len(in_pile(g, 1, HAND))
        g.press("a", 60); done = d.resolve(targets)
        if i in (4, 12):             # a card of the hand has to go
            for _ in range(4):
                if len(in_pile(g, 0, HAND)) > 1: g.shot(); g.press("a", 60)
            done = d.resolve()
        mine, their, gr, h, left = on_field(g, 0)[:5], on_field(g, 1), in_pile(g, 0, GRAVE), in_pile(g, 0, HAND), in_pile(g, 0, DECK)
        check(label + "two monsters of its Attribute are Tributed, it stands on the field", asked and done and c in mine and all(x in gr for x in m) and not in_pile(g, 0, FUSION), (asked, done, mine, gr))
        want = dict(field=[strong, small[0], raigeki, mirror], back=0, grave=len(grave) + 2, hand=0, deck=len(deck), monsters=2, me=8000, him=8000)
        if i == 0: want["field"][2] = 0
        if i == 1: want["field"][0] = 0
        if i == 3: want["field"][1] = 0; want["back"] = 1
        if i == 7: want["field"][3] = 0
        if i == 2: want["him"] = 7000
        if i == 13: want["him"] = 7200
        if i == 6: want["me"] = 9500
        if i == 11: want["hand"], want["deck"] = 1, len(deck) - 1
        if i in (4, 12): want["hand"], want["deck"], want["grave"] = 1, len(deck) - 2, 3
        if i in (5,): want["hand"], want["grave"] = 1, 3
        if i in (8, 9): want["hand"], want["deck"] = 1, len(deck) - 1
        if i == 14: want["monsters"], want["grave"] = 3, 3
        got = dict(field=[their[z] for z in (0, 1, 5, 6)], back=len(in_pile(g, 1, HAND)) - before, grave=len(gr), hand=len(h), deck=len(left), monsters=sum(x > 0 for x in mine), me=points(g, 0), him=points(g, 1))
        check(label + "Arrival Effect", got == want, {k: (got[k], want[k]) for k in want if got[k] != want[k]})
        if i == 8: check("  offers Level 4 or lower only", h == [small[0]], h)
        if i == 9: check("  offers Spell Cards only", h == [raigeki], h)
        z = mine.index(c) if c in mine else 0
        check(label + f"{atk(c)} ATK, no bonus", d.worth(0, z)[0] == atk(c), d.worth(0, z))
        g.sheet(f"collection_{i + 1:02}", 6)
        # the computer: two weak monsters of the Attribute, a stronger one against it
        weak = cards(2, attribute=a, most=1500, level=4)
        d.case([cards(1, atk=1900, level=4)[0]], weak, [-dark_hole]); pile(g, 1, FUSION, [c]); pile(g, 1, HAND, []); pile(g, 1, GRAVE, [small[0], raigeki]); pile(g, 1, DECK, [small[0], raigeki, small[1], raigeki, small[0]]); g.run(5)
        seen = computer_turn(d); check(label + "the computer summons it, and the duel goes on", any(c in f for f in seen) and phase(g) == (0, 2) and quiet(g), (seen, phase(g)))
        print("    ", points(g, 0), points(g, 1), on_field(g, 0)[:6], on_field(g, 1)[:5], in_pile(g, 1, HAND), flush=True)


def aegis():                                                        # Radiant Aegis Knight: until the end of the opponent's next turn only it can be attacked
    d = Duel(later=True); learn(d); g = d.g; knight = COLLECTION + 10
    light, weak, strong, middle = cards(2, attribute=LIGHT, least=5, most=2200), cards(1, most=1000, level=4)[0], cards(1, atk=3000)[0], cards(1, atk=1900, level=4)[0]
    def summoned(theirs):
        d.case(light + [weak], theirs, fusion=[knight]); g.write(0x02015BEE, struct.pack("<H", 1)); pile(g, 1, HAND, []); pile(g, 1, DECK, [22] * 20); ok = d.summon(); g.press("a", 60); d.resolve()
        return ok and knight in on_field(g, 0) and points(g, 0) == 8000
    ok = summoned([strong]); seen = computer_turn(d)
    check("the computer's stronger monster attacks the knight, not the weak one beside it", ok and weak in on_field(g, 0)[:5] and knight not in on_field(g, 0)[:5] and points(g, 0) == 8000 - (atk(strong) - atk(knight)), (ok, on_field(g, 0)[:5], points(g, 0)))
    ok = summoned([middle]); seen = computer_turn(d)
    check("a weaker one does not attack at all", ok and weak in on_field(g, 0)[:5] and knight in on_field(g, 0)[:5] and points(g, 0) == 8000 and on_field(g, 1)[0] == middle, (ok, on_field(g, 0)[:5], points(g, 0)))
    g.run(100); at = g.u16(TURN)
    for _ in range(3):                                              # the menu may still be closing
        if g.u16(TURN) == at: g.shot(); seen = computer_turn(d)
    check("one round later the weak one is attacked again", weak not in on_field(g, 0)[:5] and knight in on_field(g, 0)[:5], (on_field(g, 0)[:5], points(g, 0), at, g.u16(TURN), seen))
    # the computer has the knight, the player attacks
    d.case([strong, strong], [knight, weak]); at = g.u16(TURN); word = g.u32(zone(1, 0)) & 0xFFF
    guard = OURS + 30
    g.write(guard + 2, struct.pack("<H", at)); g.write(guard + 6, struct.pack("<H", word)); g.write(guard + 9, [0])
    battle(d, 0, 1); a = on_field(g, 1)[:2], points(g, 1)
    check("the player cannot choose the other monster", a == ([knight, weak], 8000), a)
    to(g, 1, 0, 0); g.press("a", 60); g.run(260); d.resolve(); a = on_field(g, 1)[:2], points(g, 1)
    check("  but the knight", a == ([0, weak], 8000 - (atk(strong) - atk(knight))), a)
    battle(d, 1, 1); check("  and with the knight gone the other one", on_field(g, 1)[:2] == [0, 0], on_field(g, 1)[:2])
    g.sheet("aegis", 6)


def toon():                                                         # Toon Kingdom, the added Field Spell
    d = Duel(); learn(d); KINGDOM, TOONS, BODY = FIRST + 26, (609, 610, 611, 801), 1
    def activate(g): to(g, 0, 11, 0); g.press("a", 60); g.shot(); g.press("right", 15); g.press("right", 15); g.press("a", 60); d.resolve()
    g = d.case([609, BODY, 611], (), (), (), hand=[KINGDOM]); before = [d.worth(0, z) for z in range(3)]; activate(g); g.shot()
    after = [d.worth(0, z) for z in range(3)]
    check("the player activates it from the hand, it stays on the field", g.u32(zone(0, 10)) & 0x7FF == KINGDOM and not in_pile(g, 0, HAND), (hex(g.u32(zone(0, 10))), in_pile(g, 0, HAND)))
    check("Toon monsters gain 500 ATK and DEF, others nothing", after == [(a + 500 * t, b + 500 * t) for (a, b), t in zip(before, (1, 0, 1))], (before, after))
    g = d.case([610, 801], [609, 608]); before = [d.worth(p, z) for p in (0, 1) for z in (0, 1)]
    lay(g, 1, 10, KINGDOM); after = [d.worth(p, z) for p in (0, 1) for z in (0, 1)]
    check("the opponent's counts for all Toons on both sides", after == [(a + 500, b + 500) for a, b in before], (before, after))
    lay(g, 1, 10, 991); d.resolve(); a = [g.u32(zone(p, z)) & 0x7FF for p in (0, 1) for z in (0, 1)]; check("another Field Spell in its place: the Toons of both sides are destroyed, Toon Alligator is an ordinary monster", a == [0, 0, 0, 608], a)
    g.sheet("toon", 4)


def toon_computer():                                                # the computer plays it by itself, when it cannot win the battle otherwise
    d = Duel(later=True); g = d.g
    d.case([801], [609]); pile(g, 1, HAND, [FIRST + 26]); pile(g, 1, DECK, [22] * 20); g.run(5); computer_turn(d); g.shot()
    check("the computer activates it from its hand", g.u32(zone(1, 10)) & 0x7FF == FIRST + 26, (hex(g.u32(zone(1, 10))), in_pile(g, 1, HAND)))
    d.case([801], [609]); pile(g, 1, HAND, [987]); pile(g, 1, DECK, [22] * 20); g.run(5); computer_turn(d)
    check("and the game's own Field Spells as before (Mountain)", g.u32(zone(1, 10)) & 0x7FF == 987, hex(g.u32(zone(1, 10))))
    g.sheet("toon_computer", 4)


def deck():                                                         # from the trunk into the deck, through the save, into a duel
    n = [FIRST, FIRST + 13, FIRST + 25]; place = lambda c: T.SAVE + 8 + 4 * c
    g = T.Game(1); g.map()
    for c in n: g.write(place(c), [2])
    g.press("r", 60); g.press("a", 90); g.shot(); g.press("a", 50); g.press("right", 50); g.press("a", 50); g.press("a", 50); g.shot()
    check("two copies go from the trunk into the main deck's Fusion Deck", g.u32(place(n[0])) >> 14 & 3 == 2 and g.u32(place(n[0])) & 1023 == 0, hex(g.u32(place(n[0]))))
    for _ in range(3): g.press("b", 60)
    g.map(); g = T.Game(chip=g.chip()); g.map()
    check("saved and loaded: deck and trunk are the same", [g.u32(place(c)) & 0xFFFF for c in n] == [0x8000, 2, 2], [hex(g.u32(place(c))) for c in n])
    g.to_duel(); g.shot(); check("they are in the Fusion Deck of the next duel, the deck still has 40 cards", in_pile(g, 0, FUSION).count(n[0]) == 2 and g.u8(SIDE(0) + 3) == 35, in_pile(g, 0, FUSION))
    g.sheet("deck")


def trade():
    """The trade screen needs two consoles: only its routine for a chosen card is run here, by itself (needs the module unicorn)."""
    import unicorn as U, unicorn.arm_const as A
    for card, want in ((0, 0), (1, 1), (1086, 1086), (1087, 0), (1113, 0), (1128, 0), (1129, 0), (1144, 0), (1145, 0), (1146, 0), (1158, 0), (1159, 0), (1160, 0), (1164, 0), (1169, 0), (1196, 0), (1211, 0)):
        m = U.Uc(U.UC_ARCH_ARM, U.UC_MODE_THUMB); m.mem_map(0x8000000, 1 << 25); m.mem_write(0x8000000, T.ROM); m.mem_map(0x2000000, 0x40000); m.mem_map(0x3000000, 0x8000)
        m.mem_write(0x3000040 + 0x4872, struct.pack("<H", card)); m.reg_write(A.UC_ARM_REG_SP, 0x3007E00)
        m.emu_start(0x8092B04 | 1, 0x8092B5A, count=200)
        got, flags = struct.unpack("<HB", m.mem_read(0x201F8B0, 3))
        check(f"card {card} chosen for a trade: {'accepted' if want else 'none'}", got == want and flags & 1 == bool(want), (got, flags))


PARTS = dict(collection_1=lambda: collection(0), collection_2=lambda: collection(1), collection_3=lambda: collection(2), aegis=aegis, arrivals_1=lambda: arrivals(0), arrivals_2=lambda: arrivals(1), arrivals_3=lambda: arrivals(2), rules=rules, battles=battles, activated=activated, computer=computer, toon=toon, toon_computer=toon_computer, deck=deck, trade=trade)
if __name__ == "__main__":
    T.main(__doc__, PARTS)
