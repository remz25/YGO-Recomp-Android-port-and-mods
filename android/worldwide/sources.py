"""Where every card can be had, and the rest of the catalogue: `Catalogue` in hack/catalogue.h. make_wwe.py notes in KNOWN whatever it lays down that gives out cards; nothing is listed by hand."""
import os, struct, sys, tomllib

HERE = os.path.dirname(os.path.abspath(__file__))
KINDS = ["booster", "shop", "boss", "convergence", "single", "challenge", "exclusive", "themed", "quest", "starter", "hidden", "mix", "test", "password", "event", "once", "master", "rival", "vagabond"]
WHEN = ["always", "owns", "points", "everybody", "everybody_10", "saturdays", "special_10", "in_a_row", "monday", "copies", "half", "chance"]
KNOWN = {}                                                          # (kind, which): card numbers
RESULT = {}                                                         # for the tests
PASSWORDS, TOKENS = 0x834500, range(0x780, 0x7D0)                   # 4 bytes for each card, its eight digits; IDs of the tokens, which nobody can own


def note(kind, which, cards): KNOWN[kind, which] = sorted(set(cards) - {0})


def boosters(rom):                                                  # -> type: card numbers (0x23D298: 32 packs with 8 lists)
    out = {}
    u32 = lambda a: struct.unpack_from("<I", rom, a)[0]
    for i in range(32):
        pack, kind = u32(0x23D298 + 8 * i), u32(0x23D29C + 8 * i); l = []
        for k in range(8):
            at, n = u32((pack & 0xFFFFFF) + 8 * k), u32((pack & 0xFFFFFF) + 8 * k + 4)
            if at >> 24 == 8: l += [struct.unpack_from("<H", rom, 0x8355FC + 2 * (c if c < 0x7D0 else 0))[0] if c < 0x7D0 else 0 for c in struct.unpack_from(f"<{n}H", rom, at & 0xFFFFFF)]
        if l: out[kind] = l
    return out


def catalogue(rom, put, string, ids, card, number, names, texts, last, width):
    """-> bytes of `Catalogue`"""
    t = tomllib.load(open(os.path.join(HERE, "sources.toml"), "rb"))
    held = boosters(rom); text = dict(always="After a won duel, your choice", owns="Own", points="Points of the game needed:", everybody="Beat all, win each cup once", everybody_10="Beat everybody ten times",
        saturdays="Saturday tournaments won:", special_10="With all ten locked packs open", in_a_row="Three victories in a row", monday="Mondays, but not every fourth", copies="Cards needed in all:", half="Own more than half of all cards", chance="")
    b = b""
    kind = lambda n: struct.unpack_from("<I", rom, 0xC00000 + 4 * n)[0] >> 20 & 31
    if {q["type"] for q in t["booster"] if "random" not in q} != set(held): sys.exit(f"sources.toml: packs {sorted({q['type'] for q in t['booster']} ^ set(held))}")
    for i, q in enumerate(t["booster"]):
        what = card(q["what"]) if q["when"] == "owns" else q.get("what", 0)
        how = q.get("how") or text[q["when"]] + (f" {q['what']}" if q["when"] == "owns" else f" {q['what']:,}" if "what" in q else "")
        if width(rom, how) > 200 or width(rom, q["name"]) > 115: sys.exit(f"sources.toml: too wide: {how}")
        b += struct.pack("<2BH2I", q["type"], WHEN.index(q["when"]), what, string(q["name"]), string(how)); note("booster", i, held[q["type"]] if "random" not in q else [n for n in range(1, 1087) if kind(n) == {"Trap": 21, "Spell": 22}[q["random"]]])
    number_id = lambda n: struct.unpack_from("<H", rom, 0xC01400 + 2 * n)[0]
    real = [n for n in range(1, last + 1) if number_id(n) not in TOKENS]
    codes, code = {}, lambda n: bytes(rom[PASSWORDS + 4 * n:PASSWORDS + 4 * n + 4])
    for n in range(1087): codes.setdefault(code(n), n)                 # the game takes the first that fits
    note("password", 0, [n for n in real if n < 1087 and codes[code(n)] == n and all(x >> 4 < 10 and x & 15 < 10 for x in code(n))])
    of = {n: [] for n in real}
    for (kind, which), cards in sorted(KNOWN.items(), key=lambda x: (KINDS.index(x[0][0]), x[0][1])):
        for n in cards:
            if n in of: of[n].append(KINDS.index(kind) << 10 | which)
            else: sys.exit(f"{kind} {which} gives out card {n}, which nobody can own.")
    order = ("event", "once", "master", "rival", "vagabond", "themed", "quest", "boss", "challenge", "hidden", "shop", "convergence", "single", "mix", "exclusive", "booster", "password", "starter", "test")
    first, flat = [0], []
    for n in range(last + 1):
        flat += sorted(of.get(n, []), key=lambda s: (order.index(KINDS[s >> 10]), s)); first.append(len(flat))
        if len(of.get(n, [])) > 48: sys.exit(f"{names[n]}: too many sources")
    themes = [(q["name"], [card(c) for c in q["cards"]]) for q in t["theme"]]
    for f, k in (("progress.toml", "set"), ("city.toml", "collection")): themes += [(q["name"], [card(c) for c in q["cards"]]) for q in tomllib.load(open(os.path.join(HERE, f), "rb"))[k] if "cards" in q]
    by_name = sorted(real, key=lambda n: (names[n].lower(), n))
    RESULT.update(of=of, names=names, order=by_name, themes=themes, first=first, flat=flat)
    starters = tomllib.load(open(os.path.join(HERE, "starter_decks.toml"), "rb"))["deck"]
    theme = put(b"".join(struct.pack("<2I", string(n), ids(l)) for n, l in themes))
    return struct.pack("<7I4B2H", put(struct.pack(f"<{len(flat)}H", *flat)), put(struct.pack(f"<{len(first)}H", *first)), put(b), theme, 0x8000000 + texts, put(struct.pack("<3I", *(string(d["name"]) for d in starters))),
                       put(struct.pack(f"<{len(by_name) + 1}H", *by_name, 0)), len(t["booster"]), len(themes), 0, 0, len(by_name), 0)
