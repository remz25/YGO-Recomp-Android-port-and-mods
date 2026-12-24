"""Tests of the Championship's rules: standings, rounds, knockout. Runs the real code in a CPU emulator.

    pip install unicorn
    python3 cards/tests/championship_league.py path/to/your_rom.gba SEED TOURNAMENTS [PART PARTS]

The expected tables come from a second implementation, below. PART of PARTS: only that share of the 11,664 tables.
"""
import collections, itertools, random, struct, sys
from championship_emulator import *

seed, count = int(sys.argv[2]), int(sys.argv[3])
part, parts = (int(sys.argv[4]), int(sys.argv[5])) if len(sys.argv) > 4 else (0, 1)
g, rnd = G(), random.Random(seed)
FIXTURES = [[(0, 1), (2, 3)], [(0, 2), (1, 3)], [(0, 3), (1, 2)]]
STANDINGS, APPLY, NEXT, WINNER, DRAW = 17, 18, 19, 20, 1
ROWS = 0x2030100


def table(results, group, tie):
    """results: 12 of 0-3 -> places, best first, with (won, drawn, lost, points)"""
    games = [(*(p + 4 * group for p in FIXTURES[r][m]), results[4 * r + 2 * group + m]) for r in range(3) for m in range(2)]
    places = range(4 * group, 4 * group + 4)

    def points(p, games):
        return sum(3 * ((a == p and x == 1) or (b == p and x == 2)) + (p in (a, b) and x == 3) for a, b, x in games)
    total = {p: points(p, games) for p in places}
    won = {p: sum((a == p and x == 1) or (b == p and x == 2) for a, b, x in games) for p in places}
    drawn = {p: sum(p in (a, b) and x == 3 for a, b, x in games) for p in places}
    played = {p: sum(p in (a, b) and x > 0 for a, b, x in games) for p in places}
    among = {p: points(p, [x for x in games if total[x[0]] == total[x[1]]]) for p in places}
    order = sorted(places, key=lambda p: (total[p], among[p], won[p], p ^ tie), reverse=True)
    return [(won[p], drawn[p], played[p] - won[p] - drawn[p], p, total[p]) for p in order]


def shown(block, group):
    g.w(B, block)
    g.w(ROWS, b"\xAA" * 40)
    g.call(ENTRY(STANDINGS), B, group, ROWS)
    raw = g.r(ROWS, 40)
    assert raw[32:] == b"\xAA" * 8
    return [(*raw[i:i + 4], raw[i + 6]) for i in range(0, 32, 8)]


def block(results, tie):
    b = bytearray(64)
    b[14] = tie
    b[52:56] = struct.pack("<I", sum(x << 2 * i for i, x in enumerate(results)))
    return bytes(b)


n = 0
for i, (games, group, tie) in enumerate(itertools.product(itertools.product((1, 2, 3), repeat=6), (0, 1), range(8))):
    if i % parts == part:
        results = [rnd.randrange(4) for _ in range(12)]         # the other group's must not matter
        for r in range(3):
            results[4 * r + 2 * group:4 * r + 2 * group + 2] = games[2 * r:2 * r + 2]
        assert shown(block(results, tie), group) == table(results, group, tie), (results, group, tie)
        n += 1
print("complete groups ok:", n)
for _ in range(300):                                            # while the group stage runs
    results = [rnd.randrange(4) for _ in range(12)]
    group, tie = rnd.randrange(2), rnd.randrange(8)
    assert shown(block(results, tie), group) == table(results, group, tie)
print("incomplete groups ok")

ends = collections.Counter()


def knockout(b, results, names, record):
    """plays on from the end of the group stage; the expected bracket is worked out here"""
    one, two = (([row[3] for row in table(results, group, b[14])]) for group in (0, 1))
    pairs = [(one[0], two[1]), (two[0], one[1])]
    known = {}
    while True:
        ko = [b[15] >> 2 * i & 3 for i in range(4)]
        assert ko[3] == 0 and 3 not in ko and all(ko[i] == x for i, x in known.items())       # no draws; nothing changes later
        known = {i: x for i, x in enumerate(ko) if x}
        if len(pairs) == 2 and 0 not in ko[:2]:
            pairs.append(tuple(pairs[i][ko[i] - 1] for i in (0, 1)))
        now = [i for i, p in enumerate(pairs) if 0 in p and not ko[i]]
        if not now:
            break
        assert b[7] == (3 if now[0] < 2 else 4) and all(ko[i] == 0 for i in range(now[0] // 2 * 2, 3))   # the others wait for the player
        other = max(pairs[now[0]])
        assert g.call(ENTRY(NEXT), B) == names[other - 1]
        mine = rnd.choice((1, 1, 2, 3))
        g.w(B + 6, [names[other - 1]])
        g.call(ENTRY(APPLY), B, mine)
        record[other - 1][0] += 1
        record[other - 1][mine] += 1
        after = g.r(B, 64)
        assert after[6] == 0 and after[24:52] == bytes(sum(record, [])) and after[8:15] == b[8:15] and after[16:23] == b[16:23] and after[52:58] == b[52:58] and after[59:] == b[59:]
        title = now[0] == 2 and mine == 1
        assert after[58] == min(255, b[58] + title)                                            # titles won
        if mine == 3:
            assert after[7] == b[7] and after[15] == b[15]                                     # again
        else:
            side = pairs[now[0]].index(0) + 1
            assert after[15] >> 2 * now[0] & 3 == (side if mine == 1 else 3 - side)
        ends["draws replayed"] += mine == 3
        b = after
    assert b[7] == 5 and all(ko[:3]) and g.call(ENTRY(NEXT), B) == 0
    champion = pairs[2][ko[2] - 1]
    assert b[23] == (champion == 0)                                                            # a pack is owed
    assert g.call(ENTRY(WINNER), B, 2) == champion
    ends["champion" if champion == 0 else "lost the final" if 0 in pairs[2] else "lost a semi-final" if 0 in pairs[0] + pairs[1] else "out in the group"] += 1


seen, wins = collections.Counter(), collections.Counter()
for _ in range(count):
    g.w(0x3000040, struct.pack("<I", rnd.getrandbits(32)))
    g.call(ENTRY(DRAW), B)
    names, record = list(g.r(B, 64)[16:23]), [[0] * 4 for _ in range(7)]
    results = [0] * 12
    for r in range(3):
        before = g.r(B, 64)
        assert before[7] == r and g.call(ENTRY(NEXT), B) == names[r]
        mine = rnd.randrange(1, 4)
        g.w(B + 6, [names[r]])
        g.call(ENTRY(APPLY), B, mine)
        after = g.r(B, 64)
        bits = struct.unpack("<I", after[52:56])[0]
        new = [bits >> 2 * i & 3 for i in range(16)]
        assert new[:4 * r] == results[:4 * r] and new[4 * r] == mine and all(new[4 * r:4 * r + 4]) and not any(new[4 * r + 4:])
        results = new[:12]
        record[r][0] += 1
        record[r][mine] += 1
        assert after[6] == 0 and (after[7] == r + 1 if r < 2 else after[7] in (3, 5)) and list(after[16:23]) == names and after[8:15] == before[8:15] and (r == 2 or after[15] == 0)
        assert after[24:52] == bytes(sum(record, [])) and after[56:60] == before[56:60]
        seen.update(new[4 * r + 1:4 * r + 4])
        for m in (1, 2, 3):
            a, b = (p + 4 * (m // 2) for p in FIXTURES[r][m % 2])
            if new[4 * r + m] < 3:
                wins[names[(a if new[4 * r + m] == 1 else b) - 1] - 1, "won"] += 1
                wins[names[(b if new[4 * r + m] == 1 else a) - 1] - 1, "lost"] += 1
    knockout(after, results, names, record)
if count:
    print(dict(ends))
    total = sum(seen.values())
    print("tournaments ok:", count, "| simulated: first", round(100 * seen[1] / total), "% second", round(100 * seen[2] / total),
          "% draws", round(100 * seen[3] / total, 1), "%")
    print("won % by opponent 1-28:", *(round(100 * wins[i, "won"] / max(1, wins[i, "won"] + wins[i, "lost"])) for i in range(28)))
