"""New ATK and DEF for the game's own monsters, those of the 2004 version, and how far the search effects reach. Used by make_wwe.py before the cards are added."""
import os, struct, sys, tomllib
import added_cards

HERE = os.path.dirname(os.path.abspath(__file__))
# "cmp ATK, #1500" of Sangan's search and of the six that a battle sends to the Graveyard, in the routine 0x50C88 that lists what a card may choose. The Witch of
# the Black Forest (0x515CA, DEF) and Backup Soldier (0x51BAA) have limits of their own and keep them.
LIMITS = {0x50FC2: ["Sangan"], 0x51DC0: ["Giant Rat", "UFO Turtle", "Shining Angel", "Mother Grizzly", "Flying Kamakiri #1", "Mystic Tomato"]}

WIDE = lambda digits: b"".join(bytes([0x82, 0x4F + int(c)]) for c in digits)         # the Japanese text's digits
OLD_LIMIT = (b"1500", b"1 500", b"1.500", b"1,500", WIDE("1500"))
def NEW_LIMIT(old, limit): return WIDE(str(limit)) if old == OLD_LIMIT[-1] else old.replace(b"5", str(limit)[1].encode())


def values():
    """-> name in this game to (ATK, DEF)"""
    ours = tomllib.load(open(os.path.join(HERE, "stats.toml"), "rb"))
    old = tomllib.load(open(os.path.join(HERE, "../cards/balance.toml"), "rb"))
    called = lambda c: ours["called"].get(c, c)
    out = {called(c): tuple(v) for k, l in old.items() if k != "search" for c, v in l.items() if c not in ours["missing"]}
    return {**out, **{c: tuple(v) for c, v in ours["rounded"].items()}}, {c: (called(c), n) for c, n in old["search"].items()}


def lay(rom, names):
    """names: lower-case name -> every number that has it"""
    want, search = values()
    for c, (atk, defence) in want.items():
        if c.lower() not in names: sys.exit(f"stats.toml: no card is called {c!r}.")
        if atk % 100 or defence % 100 or max(atk, defence) > 5000: sys.exit(f"stats.toml: {c}: full hundreds up to 5000.")
        for n in names[c.lower()]:
            at = added_cards.STATS + 4 * n; word = struct.unpack_from("<I", rom, at)[0]
            assert 1 <= word >> 20 & 31 <= 20, c
            struct.pack_into("<I", rom, at, word >> 18 << 18 | atk // 10 << 9 | defence // 10)
    where, by = added_cards.literals(rom)
    for at, group in LIMITS.items():
        limit = {search[c][1] for c in group}
        if len(limit) != 1: sys.exit(f"balance.toml: {group} share one limit.")
        limit = limit.pop(); place = by[at]
        assert struct.unpack_from("<I", rom, place)[0] == 1500 and [a for a, p in by.items() if p == place] == [at], hex(at)
        struct.pack_into("<I", rom, place, limit)
        for c in group:
            for n in names[search[c][0].lower()]:
                for table, base in added_cards.TEXTS:               # each language has its own text; the new number is as long as the old one
                    text = struct.unpack_from("<I", rom, table + 4 * n)[0] + base
                    end = rom.index(0, text); found = [w for w in OLD_LIMIT if rom.count(w, text, end) == 1]
                    if not found and any(NEW_LIMIT(w, limit) in rom[text:end] for w in OLD_LIMIT): continue      # a second picture with the same text
                    if not found: sys.exit(f"{c}: no limit in its text: {bytes(rom[text:end])}")
                    p = rom.index(found[0], text); new = NEW_LIMIT(found[0], limit); rom[p:p + len(new)] = new
    return want
