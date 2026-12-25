"""Reads opponents.toml, the decks of the ordinary opponents, and checks them against the game's cards and limits."""
import os, re, struct, sys, tomllib

HERE = os.path.dirname(os.path.abspath(__file__))
LIMITS, STATS, NUMBERS = 0x23F6F4, 0x832B84, 0x833C80
LISTS = 26
NOT_FOR_IT = {"Kycoo the Ghost Destroyer"}                          # when the computer's hits, the player is asked which cards to remove
PLAYS = {12: 0x100, 13: 0x200}                                      # as the game's own lists have it (0x02015BEC): burning, Exodia; the other lists 0, or 0xF if smart.
# Without 0x20 (lists 14, 21) and 0x80 (list 12): those only make the game put cards of its own into the deck (0x6B432).


def known(bosses):
    """The cards the original opponents (audit/WE_OPPONENT_DECKS.md) and the bosses play."""
    out = {c for b in bosses for c in b["deck"]}
    for line in open(os.path.join(HERE, "audit/WE_OPPONENT_DECKS.md")).read().split("\n"):
        out |= {c for _, c in re.findall(r"(\d)x ([^\n]*?)(?=, \dx|\.$)", line)}
    return out - NOT_FOR_IT


def limits(rom):
    """-> card number -> copies the game allows. Of a card with more copies than that it throws out every single one when the duel starts (0x67B44)."""
    u16 = lambda a: struct.unpack_from("<H", rom, a)[0]
    limit = {u16(LIMITS + 4 * i): u16(LIMITS + 4 * i + 2) for i in range(50)}
    return lambda n: limit.get(u16(NUMBERS + 2 * n), 3)


def read(rom, number, bosses):
    """-> for lists 1 to 26: (card numbers, then those of the Fusion Deck), how the computer plays"""
    u32 = lambda a: struct.unpack_from("<I", rom, a)[0]
    limit, played, out, wrong = limits(rom), known(bosses), {}, []
    for d in tomllib.load(open(os.path.join(HERE, "opponents.toml"), "rb"))["deck"]:
        who, cards = f"list {d['list']} ({d['duelist']})", []
        for part in ("main", "fusion"):
            for c, n in d.get(part, {}).items():
                if c not in number: wrong.append(f"{who}: no card is called {c!r}"); continue
                stats = u32(STATS + 4 * number[c]); kind, type_ = stats >> 18 & 3, stats >> 20 & 31
                if (kind == 2 and type_ < 21) != (part == "fusion"): wrong.append(f"{who}: {c} is in the wrong deck")
                if n > limit(number[c]): wrong.append(f"{who}: {n} x {c}")
                if (type_ > 20 or kind == 1) and c not in played: wrong.append(f"{who}: was never seen in the computer's hands: {c}")
                cards += [number[c]] * n
        size = sum(d["main"].values())
        if not 40 <= size <= 60: wrong.append(f"{who}: {size} cards")
        out[d["list"]] = cards, PLAYS.get(d["list"], 0xF if d.get("smart") else 0)
    if sorted(out) != list(range(1, LISTS + 1)): wrong.append("each list once, 1 to 26")
    if wrong: sys.exit("opponents.toml:\n  " + "\n  ".join(wrong))
    return out
