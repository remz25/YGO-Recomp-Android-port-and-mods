#!/usr/bin/env python3
"""Plays Destiny Board and Yami Bakura's cards around it (hack/bakura.c), his prizes in "Destiny's Meeting", in an emulator (mGBA).

usage: test_bakura.py <finished .gba> <saved game> [tests ...] [--pictures folder]        tests: see PARTS at the end
"""
import struct
import test_wwe as T
from test_marik import *

MASTERY, SENTENCE, SANCTUARY, CURSE, BANISHMENT, MALICE = range(1191, 1197)
BOARD, I, L_, N, A, NECRO = 68, 364, 365, 366, 367, 503; WORD = [I, N, A, L_]
REMOVED = (0xB84, 6); FIENDS = [237, 246, 125, 408]
FIEND = 3
def gone(g, p=0): return sorted(in_pile(g, p, REMOVED))
def held(g, p=0): return in_pile(g, p, HAND)
def below_(g, p=0): return in_pile(g, p, DECK)
def back_row(g, p=0): return on_field(g, p)[5:]
def ended(g): return g.u8(0x03000040 + 0x4870) >> 6


BK = 0x0202D500                                                     # hack/converge.c: Bakura
def ready(d, *a, **k):
    """d.case, and what the hack has seen until now is forgotten: the cards have lain there for a while"""
    removed = k.pop("removed", None); d.case(*a, **k); g = d.g
    if removed: pile(g, 0, REMOVED, removed)
    g.write(BK, bytes(0x60)); g.run(6); g.write(BK + 60, bytes(2)); g.write(BK + 64, bytes(1))


def shown():
    d = Duel(later=True); learn(d); g = d.g
    for c, w, l in ((CURSE, (2800, 2200), 8), (BANISHMENT, (1600, 0), 3), (MALICE, (1600, 0), 3)):
        ready(d, [c]); s = stat(c); check(f"{name_of(c)}: {w}, DARK, Fiend, Level {l}", d.worth(0, 0) == w and (s >> 20 & 31, s >> 25 & 15, s >> 29) == (FIEND, l, DARK), (d.worth(0, 0), hex(s)))
    for c, w in ((MASTERY, (22, 0)), (SENTENCE, (21, 4)), (SANCTUARY, (22, 2))): s = stat(c); check(f"{name_of(c)}: the right kind of card", (s >> 20 & 31, s >> 17 & 7) == w, (s >> 20 & 31, s >> 17 & 7))
    for c in range(MASTERY, MALICE + 1): d.case(hand=[c]); to(g, 0, 11, 0); g.shot(); g.press("a", 60); g.press("a", 90); g.shot(); g.press("down", 40); g.shot(); g.press("down", 40); g.shot(); g.press("b", 60)
    g.sheet("bakura_shown", 8)


def board():
    """Destiny Board as the game has it: one message in each End Phase of the opponent"""
    d = Duel(later=True); learn(d); g = d.g
    ready(d, [], [], [BOARD], [], hand=[22], deck=[22, 23, N, I, A, L_] + [22] * 9); pile(g, 1, HAND, [22]); pile(g, 1, DECK, [22] * 20); seen = []
    for t in range(6):
        turns(d); g.shot(); seen.append(back_row(g)[1:5])
        if ended(g): break
    check("a message in every turn of the opponent: I, N, A, L", seen[:3] == [[I, 0, 0, 0], [I, N, 0, 0], [I, N, A, 0]], seen); check("  and with the last one the duel is won", ended(g) == 1, (ended(g), seen))
    ready(d, [], [], [BOARD, I], [], hand=[22, L_], deck=[22] * 9 + [A]); pile(g, 1, HAND, [22]); pile(g, 1, DECK, [22] * 20); turns(d); check("the next that can be found: N is nowhere, so A", back_row(g)[:3] == [BOARD, I, A], back_row(g)); turns(d); check("  out of the hand too", L_ in back_row(g), (back_row(g), held(g)))
    g.sheet("bakura_board", 5)


def mastery():
    d = Duel(later=True); learn(d); g = d.g
    ready(d, [], [], hand=[MASTERY, 22, 23], deck=[24, BOARD, CURSE, 25], grave=[NECRO]); m = offered(g, 0); ok = use(d, 0, ACTIVATE, lists=(0x7E, 0x7B), pick=[0, 0])
    check("Dark Spirit's Mastery: the card chosen is discarded, Destiny Board comes to the hand", ok and sorted(held(g)) == [23, BOARD] and dead(g) == sorted([22, NECRO, MASTERY]) and size(g) == 3, (hex(m), state(g), held(g), dead(g)))
    ready(d, [], [], hand=[MASTERY, 22], deck=[24, BOARD, CURSE, 25], grave=[NECRO]); use(d, 0, ACTIVATE, lists=(0x7E, 0x7B), pick=[0, 2]); check("  or a Level 8 Fiend out of the Graveyard", held(g) == [NECRO] and dead(g) == sorted([22, MASTERY]) and size(g) == 4, (held(g), dead(g)))
    ready(d, [], [], hand=[MASTERY], deck=[24, BOARD]); check("  nothing to discard: not offered", not offered(g, 0) & ACTIVATE); d.leave()
    ready(d, [], [], hand=[MASTERY, 22], deck=[24, 23]); check("  nothing to find: not offered", not offered(g, 0) & ACTIVATE); d.leave()
    ready(d, [], [], hand=[MASTERY, MASTERY, 22, 23], deck=[24, BOARD, BOARD, 25]); use(d, 0, ACTIVATE, lists=(0x7E, 0x7B), pick=[1, 0]); check("  once per turn", MASTERY in held(g) and not offered(g, held(g).index(MASTERY)) & ACTIVATE, held(g)); d.leave()
    g.sheet("bakura_mastery", 6)
def yard(g):
    to(g, 0, 14); g.press("a", 40); m = g.u32(MENU); m = m >> 10 & 0xFFFF if m & 1 else 0; g.shot(); return m          # not open: the list came at once
def bottom(d, **k):
    g = d.g; m = yard(g)
    if not m & ACTIVATE: g.press("b", 90); d.leave(); return False
    for _ in range(bin(m & ACTIVATE - 1).count("1")): g.press("right", 16)
    g.press("a", 60); go(d, **k); return True
def mastery_2():
    """Out of the Graveyard: messages under the Deck, as many cards drawn"""
    d = Duel(later=True); learn(d); g = d.g
    ready(d, [], [], hand=[I, 22, BOARD], deck=[24, 25, 23, 26, 27], grave=[MASTERY, N, I, A]); ok = bottom(d, lists=(0x7E,), pick=[0, 0, 0, 0])
    check("four names, four cards", ok and below_(g)[-4:] != [] and len(below_(g)) == 5 and set(below_(g)[1:]) == {N, I, A, BOARD}, (ok, below_(g), held(g), dead(g), gone(g))); check("  the Mastery is out of play", MASTERY in gone(g) and MASTERY not in dead(g), (gone(g), dead(g))); check("  and the drawn ones are those from the top", sorted(held(g)) == sorted([I, 22, 24, 25, 23, 26]), held(g))
    ready(d, [], [], hand=[22], deck=[24, 25, 23], grave=[MASTERY, MASTERY, N, I]); ok = bottom(d, no=(0x7C,)); check("only one if you want", ok and len(held(g)) == 2 and len(below_(g)) == 3, (held(g), below_(g))); check("  once per turn", not bottom(d)); d.leave()
    ready(d, [], [], hand=[MASTERY, 22, 23], deck=[24, BOARD, 25, 26], grave=[I]); use(d, 0, ACTIVATE, lists=(0x7E, 0x7B)); check("not in the turn it went there", not bottom(d), dead(g)); turns(d); check("  but in the next one", bottom(d), (dead(g), phase(g)))
    ready(d, [], [], hand=[22], deck=[24], grave=[MASTERY, 23]); check("no message there: not offered", not bottom(d)); d.leave()
    ready(d, [], [], hand=[I], deck=[24], grave=[23]); check("no Mastery there: not offered", not bottom(d)); d.leave()
    g.sheet("bakura_below", 6)


def sentence():
    d = Duel(later=True); learn(d); g = d.g
    ready(d, [], [], [BOARD, I, -SENTENCE], hand=[22], grave=[237, 23, CURSE], deck=[24, N, 25]); pile(g, 0, REMOVED, [246]); ok = turn_over(d, 2, lists=(0x7E, 0x7D), pick=[0, 0])
    check("Sentence of Doom: two cards of the Board, two Fiends", ok and len(held(g)) == 3 and SENTENCE in back_row(g), (ok, held(g), dead(g), gone(g), back_row(g)))
    ready(d, [], [], [BOARD, I, N, -SENTENCE], hand=[], grave=[237, 23], deck=[24, 25]); pile(g, 0, REMOVED, [246]); ok = turn_over(d, 3, lists=(0x7D,)); check("  one of them from out of play", ok and sorted(held(g)) == [237, 246] and gone(g) == [] and dead(g) == [23], (held(g), dead(g), gone(g)))
    ready(d, [], [], [BOARD, I, -SENTENCE], hand=[22], grave=[237, 246], deck=[24, N, 25, L_]); ok = turn_over(d, 2, no=(0x7F,), lists=(0x78,), pick=[1]); check("or a message: it goes to the Graveyard, L lies there", ok and set(back_row(g)[:5]) >= {BOARD, I, L_} and SENTENCE in dead(g) and SENTENCE not in back_row(g), (back_row(g), dead(g), below_(g)))
    ready(d, [], [], [BOARD, -SENTENCE], hand=[22], grave=[N], deck=[24, 25]); ok = turn_over(d, 1); g.run(150); check("  the only one, out of the Graveyard", ok and N in back_row(g) and N not in dead(g) and held(g) == [22], (back_row(g), dead(g), held(g)))
    ready(d, [], [], [BOARD, I, SENTENCE], hand=[N], deck=[24, 25]); to(g, 0, 5, 2); g.press("a", 40); m = g.u32(MENU) >> 10 & 0xFFFF; g.shot()
    if m & ACTIVATE:
        for _ in range(bin(m & ACTIVATE - 1).count("1")): g.press("right", 16)
        g.press("a", 60); go(d)
    check("face-up: from the menu, out of the hand", bool(m & ACTIVATE) and N in back_row(g) and held(g) == [], (hex(m), back_row(g), held(g)))
    ready(d, [], [], [BOARD, I, SENTENCE], hand=[22], grave=[237, 246, 125], deck=[24, 25]); to(g, 0, 5, 2); g.press("a", 40); m = g.u32(MENU) >> 10 & 0xFFFF
    for _ in range(bin(m & ACTIVATE - 1).count("1")): g.press("right", 16)
    g.press("a", 60); go(d, lists=(0x7D,), no=(0x7A,)); check("  only one Fiend if you want", len(held(g)) == 2, held(g)); to(g, 0, 5, 2); g.press("a", 40); check("  once per turn", not (g.u32(MENU) >> 10 & 0xFFFF) & ACTIVATE); d.leave()
    ready(d, [], [], [-SENTENCE], hand=[22], grave=[237], deck=[24, 25]); check("nothing to do: not offered", not turn_over(d, 0)); d.leave()
    g.sheet("bakura_sentence", 6)


def curse():
    d = Duel(later=True); learn(d); g = d.g
    ready(d, [], [22], hand=[CURSE, 22], deck=[24]); pile(g, 0, REMOVED, [237, 246, 1, 23]); m = offered(g, 0); ok = use(d, 0, SPECIAL); check("Curse Necrofear: out of the hand, three Fiends back to the Deck", ok and standing(g) == [CURSE] and gone(g) == [23] and sorted(below_(g)) == sorted([24, 237, 246, 1]), (hex(m), state(g), gone(g), below_(g), dead(g))); check("  neither Summon nor Set", not m & (SUMMON | SET), hex(m))
    ready(d, [], [22], hand=[CURSE, 22], deck=[24]); pile(g, 0, REMOVED, [237, 246, 1, 408, 125]); ok = use(d, 0, SPECIAL, lists=(0x7E,), pick=[1, 1, 1]); check("  chosen out of five", ok and standing(g) == [CURSE] and sorted(gone(g)) == sorted([237, 125]), (state(g), gone(g), below_(g)))
    ready(d, [], [22], hand=[CURSE, 22], deck=[24]); pile(g, 0, REMOVED, [237, 246, 23]); check("  two are not enough", not offered(g, 0) & SPECIAL); d.leave()
    g.sheet("bakura_curse", 6)
def curse_2():
    """Destroyed by the opponent: back in the End Phase, and it destroys"""
    d = Duel(later=True); learn(d); g = d.g; dark, = named("Raigeki"); a, b = small(2)
    ready(d, [CURSE], [a], [242, 817], [-37, -38], hand=[22], deck=[24] * 5); computer(g, [dark, 22]); attacked(d); check("destroyed by the opponent's Raigeki: it comes back", standing(g) == [CURSE], (state(g), dead(g))); check("  and two cards go, one for each name", len(standing(g, 1)) + len([c for c in back_row(g, 1)[:5] if c]) <= 1, (on_field(g, 1), dead(g, 1)))
    ready(d, [CURSE], [], [], [], hand=[22], deck=[24] * 5); computer(g, [22]); g.write(BK + 42, bytes(2)); hand(d, 0, 0) if 0 else None; attacked(d); check("nothing has happened to it: it stays", standing(g) == [CURSE], state(g))
    big = high(3000); ready(d, [CURSE], [big], [], [], hand=[22], deck=[24] * 5); computer(g, [22]); attacked(d); check("destroyed in battle: it comes back too", standing(g) == [CURSE], (state(g), dead(g), points(g, 0)))
    g.sheet("bakura_curse_2", 6)
def high(least): return 802 if least == 3000 else next(n for n in range(1, 1087) if stat(n) >> 20 & 31 <= 20 and (stat(n) >> 9 & 511) * 10 >= least and stat(n) >> 18 & 3 == 0 and not stat(n) >> 17 & 1 and "Token" not in name_of(n))
SPECIAL = 0x800


def sanctuary():
    """Spirit Messages as monsters"""
    d = Duel(later=True); learn(d); g = d.g
    def sanct(mine, theirs, spells=(), hand=(22,), deck=(24, N, 25, L_, A), theirs_hand=(22,), **k):
        ready(d, mine, theirs, list(spells), [], hand=[SANCTUARY] + list(hand), deck=list(deck), **k); use(d, 0, ACTIVATE); pile(g, 1, HAND, list(theirs_hand)); pile(g, 1, DECK, [22] * 20)
    sanct([], [], [BOARD, I]); check("Dark Sanctuary is activated", on_field(g, 0)[10:] == [SANCTUARY] or number(g, 10) == SANCTUARY, on_field(g, 0)); g.shot(); turns(d); g.shot()
    check("the message comes as a monster", N in standing(g) and N not in back_row(g), state(g)); check("  0 ATK, 0 DEF", d.worth(0, standing_at(g, N)) == (0, 0), d.worth(0, standing_at(g, N))); to(g, 0, 0, standing_at(g, N)); g.shot(); g.press("a", 40); g.shot(); g.press("b", 40)
    turns(d); turns(d); check("  and FINAL with them wins", ended(g) == 1, (state(g), back_row(g)))
    sanct([], [], [BOARD, I]); turns(d, yes=False); check("answered with No: the Spell & Trap Zone", N in back_row(g) and N not in standing(g), (state(g), back_row(g)))
    a, = small(1); sanct([N, a], [22], [BOARD, I], deck=[24, 25]); m = menu_of(g, 0); check("a message has no menu but View", not m & ~1, hex(m)); d.leave()
    g.sheet("bakura_sanctuary", 6)
def onto(d, **k):
    """Lays Dark Sanctuary on the field without its activation"""
    ready(d, *k.pop("cards"), **k); lay(d.g, 0, 10, SANCTUARY, True); d.g.run(10)
def attacked(d, **k):
    """The computer's turn: every question is answered with yes unless its text has a word of `no`. -> the texts, the player's Life Points at the end of it"""
    no = k.get("no", ()); g = d.g; texts = []; seen = 0; g.press("b", 60)
    if message(g): g.press("down", 12)
    g.press("a", 60)
    for _ in range(400):
        t, ph = phase(g)
        if t: seen = 1
        elif seen: break
        if message(g):
            g.run(20); g.shot(); s = asks(g); texts.append(s)
            if s in no: g.press("right", 20)
            g.press("a", 40)
        elif resolving(g) and g.u8(STEP) in (0x7E, 0x7D, 0x7B): g.shot(); g.press("right", 14); g.press("a", 40)
        else: g.run(12)
    return texts
def asks(g): return {4: "malice", 1: "place"}.get(g.u8(BK + 68)) or {3: "banishment"}.get(g.u8(BK + 70), "other")          # what the question on the screen is about
def computer(g, hand=(22,), deck=(22,) * 20): pile(g, 1, HAND, list(hand)); pile(g, 1, DECK, list(deck))
def toss():
    """Dark Sanctuary's coin"""
    d = Duel(later=True); learn(d); g = d.g; a = high(2000); w = (stat(a) >> 9 & 511) * 10; got = set()
    for i in range(6):
        onto(d, cards=([], [a]), hand=[22], deck=[24] * 5); computer(g); g.run(7 * i); l = points(g, 0), points(g, 1); attacked(d); heads = g.u8(BK + 71); got.add(heads); n = points(g, 0), points(g, 1)
        check(f"{'heads: no attack, half its ATK to its player' if heads else 'tails: the attack goes on'}", (l[0] - n[0], l[1] - n[1]) == ((0, w // 2) if heads else (w, 0)), (l, n, w))
        if len(got) == 2: break
    check("both sides have come up", got == {0, 1}, got); g.sheet("bakura_toss", 6)
def through():
    """Messages in the Monster Zone and the opponent's attacks and cards"""
    d = Duel(later=True); learn(d); g = d.g; a = high(2000); w = (stat(a) >> 9 & 511) * 10; hole, = named("Dark Hole"); storm, = named("Heavy Storm")
    ready(d, [N, A], [a], [BOARD, I], [], hand=[22], deck=[24] * 5); computer(g); l = points(g, 0); attacked(d); check("they are no targets: the attack is direct", l - points(g, 0) == w and sorted(standing(g)) == sorted([N, A]), (l, points(g, 0), state(g)))
    ready(d, [N, A, 23], [a], [BOARD, I], [], hand=[hole], deck=[24] * 5); use(d, 0, ACTIVATE); g.run(100); check("Dark Hole does nothing to them", sorted(standing(g)) == sorted([N, A]) and standing(g, 1) == [] and 23 in dead(g), (state(g), dead(g, 1), dead(g)))
    ready(d, [N, 23], [a], [BOARD, I], [], hand=[storm], deck=[24] * 5); use(d, 0, ACTIVATE); g.run(100); check("Destiny Board gone: the messages go too, wherever they are", N not in on_field(g, 0) and N in dead(g) and I in dead(g) and 23 in standing(g), (on_field(g, 0), dead(g)))
    typhoon, = named("Mystical Space Typhoon"); ready(d, [N, A], [a], [BOARD, I], [], hand=[typhoon], deck=[24] * 5); hand(d, 0, ACTIVATE); g.run(60); g.press("a", 60) if message(g) else None; to(g, 0, 5, 1); g.shot(); g.press("a", 60); go(d); g.run(150); check("  one message destroyed: Destiny Board and the rest as well", on_field(g, 0)[:10] == [0] * 10 and {BOARD, I, N, A} <= set(dead(g)), (on_field(g, 0), dead(g)))
    t = next(n for n in range(1, 1087) if stat(n) >> 20 & 31 <= 20 and stat(n) >> 25 & 15 in (5, 6) and stat(n) >> 18 & 3 == 0); ready(d, [N], [], [BOARD, I], [], hand=[t], deck=[24] * 5); check("no Tribute", not offered(g, 0) & SUMMON, hex(offered(g, 0)))
    b, = small(1); ready(d, [a], [N, A], [], [BOARD, I], hand=[22], deck=[24] * 5); l = points(g, 1); T_attack(d); g.run(200); check("the player attacks past the opponent's", l - points(g, 1) == w and len(standing(g, 1)) == 2, (l, points(g, 1), state(g)))
    g.sheet("bakura_through", 6)
def T_attack(d, z=0):
    g = d.g; g.press("b", 60)
    if message(g): g.press("a", 60)
    for _ in range(12):
        if phase(g)[1] == 3: break
        g.run(20)
    g.run(60); to(g, 0, 0, z); g.press("a", 40); m = g.u32(MENU) >> 10 & 0xFFFF; g.shot()
    if not m & 0x80: return False
    for _ in range(bin(m & 0x7F).count("1")): g.press("right", 16)
    g.press("a", 60); g.shot(); g.press("a", 60) if not quiet(g) else None; go(d, limit=60); g.shot(); return True
def banishment():
    d = Duel(later=True); learn(d); g = d.g; a = high(2000); w = (stat(a) >> 9 & 511) * 10
    ready(d, [], [a], hand=[BANISHMENT, 22], grave=[CURSE], deck=[24] * 5); computer(g); l = points(g, 0), points(g, 1); q = attacked(d); n = points(g, 0), points(g, 1)
    check("Dark Spirit of Banishment, from the hand: the Fiend stands the attack", "banishment" in q and standing(g) == [CURSE] and BANISHMENT in dead(g) and n[0] == l[0] and l[1] - n[1] == 2800 - w, (q, state(g), dead(g), l, n))
    ready(d, [], [a], hand=[BANISHMENT, 22], grave=[CURSE], deck=[24] * 5); computer(g); l = points(g, 0); q = attacked(d, no=("banishment",)); check("  No: the attack goes on", l - points(g, 0) == w and BANISHMENT in held(g), (q, l, points(g, 0), held(g)))
    ready(d, [BANISHMENT], [a], hand=[22], grave=[CURSE], deck=[24] * 5); computer(g); l = points(g, 0), points(g, 1); q = attacked(d); n = points(g, 0), points(g, 1); check("  from the field, attacked itself", standing(g) == [CURSE] and BANISHMENT in dead(g) and n == (l[0], l[1] - 2800 + w), (q, state(g), dead(g), l, n))
    ready(d, [], [a], hand=[BANISHMENT, 22], grave=[572], deck=[24] * 5); computer(g); q = attacked(d); check("no Fiend of Level 8 there: no question", "banishment" not in q, q)
    c = high(3000); ready(d, [CURSE], [c], hand=[22], grave=[BANISHMENT], deck=[24] * 5); computer(g); attacked(d); check("a Fiend of Level 8 destroyed in battle: that is the Damage Step", BANISHMENT in dead(g), held(g))
    ready(d, [NECRO], [], hand=[22], grave=[BANISHMENT], deck=[24] * 5); computer(g, named("Raigeki")); attacked(d); check("a Fiend of Level 8 goes to the Graveyard: the Dark Spirit comes back to the hand", BANISHMENT in held(g), (held(g), dead(g), state(g)))
    g.sheet("bakura_banishment", 6)
def malice():
    d = Duel(later=True); learn(d); g = d.g; pot, = named("Pot of Greed")
    ready(d, [], [], hand=[MALICE, 22], grave=[CURSE], deck=[24] * 5); computer(g, [pot]); q = attacked(d); check("Dark Spirit of Malice: the opponent's Pot of Greed, then the Fiend", "malice" in q and CURSE in standing(g) and MALICE in dead(g), (q, state(g), dead(g), dead(g, 1), held(g, 1)))
    ready(d, [], [], hand=[MALICE, 22], grave=[CURSE], deck=[24] * 5); computer(g, [pot]); q = attacked(d, no=("malice",)); check("  No: it stays", MALICE in held(g) and standing(g) == [], (q, held(g)))
    ready(d, [], [], hand=[MALICE, 22], grave=[NECRO], deck=[24] * 5); computer(g, [pot]); q = attacked(d); check("  Dark Necrofear that was never Summoned properly cannot come", "malice" not in q, q)
    ready(d, [MALICE], [], hand=[pot, 22], grave=[CURSE], deck=[24] * 9); use(d, 0, ACTIVATE); check("  not for your own card", MALICE in standing(g) and CURSE in dead(g), state(g))
    ready(d, [], [MALICE], hand=[pot, 22], deck=[24] * 9); computer(g); pile(g, 1, GRAVE, [CURSE]); use(d, 0, ACTIVATE); g.run(200); check("the computer uses it as well", CURSE in standing(g, 1) and MALICE in dead(g, 1), (state(g), dead(g, 1)))
    g.sheet("bakura_malice", 6)
def plays():
    """The computer with these cards"""
    d = Duel(later=True); learn(d); g = d.g
    def turn(mine, theirs, my_spells, their_spells, hand, deck=(22, 25) * 6, grave=(), removed=()):
        ready(d, mine, theirs, my_spells, their_spells, hand=[22], deck=[24] * 9); computer(g, hand, deck); pile(g, 1, GRAVE, list(grave)); pile(g, 1, REMOVED, list(removed)); g.run(6); g.write(BK + 60, bytes(2)); computer_turn(d); g.shot(); return state(g)
    s = turn([], [], [], [-BOARD], [22], [22] * 4 + [I, N, A, L_]); computer_turn(d); check("it turns Destiny Board up, and the first message comes at the end of the player's turn", BOARD in back_row(g, 1) and I in on_field(g, 1), (on_field(g, 1), held(g, 1)))
    turn([], [], [], [], [BOARD, 22], [22] * 4 + [I, N, A, L_]); check("  and lays it, out of the hand", BOARD in back_row(g, 1), (on_field(g, 1), held(g, 1)))
    turn([], [], [], [], [MASTERY, 25], [22] * 4 + [BOARD, I, N, A, L_]); check("Dark Spirit's Mastery fetches it", MASTERY in dead(g, 1) and BOARD in back_row(g, 1), (on_field(g, 1), held(g, 1), dead(g, 1)))
    turn([], [], [], [BOARD, I], [SANCTUARY, 22], [22] * 4 + [N, A, L_]); computer_turn(d); check("Dark Sanctuary, and from then on the messages are monsters", number(g, 10, 1) == SANCTUARY and N in back_row(g, 1) and A in standing(g, 1), (on_field(g, 1), number(g, 10, 1)))
    turn([], [], [], [BOARD, I, -SENTENCE], [22], [22] * 4 + [N, A, L_]); check("Sentence of Doom: two messages in one turn", {N, A} <= set(on_field(g, 1)) and SENTENCE in dead(g, 1), (on_field(g, 1), dead(g, 1)))
    turn([5], [], [], [], [CURSE, 22], removed=[237, 246, 1]); check("Curse Necrofear", CURSE in standing(g, 1), (on_field(g, 1), gone(g, 1)))
    turn([], [], [], [BOARD, I], [25], [22] * 12, grave=[MASTERY, N, A]); check("the Mastery puts the messages back under the Deck", MASTERY in gone(g, 1) and N not in dead(g, 1), (dead(g, 1), gone(g, 1), held(g, 1)))
    ready(d, [5], [], [], [], hand=[22], deck=[24] * 9); computer(g, [BANISHMENT, 22]); pile(g, 1, GRAVE, [CURSE]); l = points(g, 1); T_attack(d); g.run(300); check("Dark Spirit of Banishment against the player's attack", CURSE in standing(g, 1) and points(g, 1) == l and BANISHMENT in dead(g, 1), (state(g), points(g, 1), l))
    g.sheet("bakura_plays", 6)
def number(g, z, p=0): return g.u32(0x201900C + 0x94 * z + 0xD64 * p) & 0x7FF
def standing_at(g, c, p=0): f = on_field(g, p)[:5]; return f.index(c) if c in f else 0
def menu_of(g, z, row=0): to(g, 0, row, z); g.press("a", 40); return g.u32(MENU) >> 10 & 0xFFFF


PARTS = dict(plays=plays, curse_2=curse_2, toss=toss, through=through, banishment=banishment, malice=malice, sanctuary=sanctuary, shown=shown, board=board, mastery=mastery, mastery_2=mastery_2, sentence=sentence, curse=curse)
if __name__ == "__main__":
    T.main(__doc__, PARTS)
