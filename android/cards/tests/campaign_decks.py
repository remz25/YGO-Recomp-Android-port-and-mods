"""Test of the campaign decks: builds all 28 with the game's own routine in a CPU emulator and checks them.

    pip install unicorn
    python3 cards/tests/campaign_decks.py path/to/your_rom.gba [report.md]

Compares what the game builds with campaign_decks.toml, looks up every card in the ROM, and checks sizes, copies, Fusion
materials and Rituals. With a second argument it writes the result as a table.
"""
import collections, struct, sys, tomllib
import championship_emulator as emulator
from championship_emulator import *

BUILD, CAMPAIGN, PLAYER = 0x8074818, 0x802F319, 0x201BFB4 + 0x13C4
TABLE, NOTES = 0xC483EC, 0x20154F4
RITUALS = {"Black Illusion Ritual": "Relinquished", "Dark Magic Ritual": "Magician of Black Chaos", "Curse of the Masked Beast": "The Masked Beast"}
rom, original = ROM, open(sys.argv[1], "rb").read()
u16 = lambda at: struct.unpack_from("<H", rom, at)[0]
number, twice, word = {}, {}, {}
for i in range(1138):
    a = 0x56E00C + struct.unpack_from("<I", rom, 0x58ACF4 + 4 * (6 * i + 1))[0]
    name = rom[a:rom.index(0, a)].decode("cp1252")
    if name in number:
        name += " 2"
    number[name] = i + 1
    word[i + 1] = struct.unpack_from("<I", rom, 0x663A04 + 4 * i)[0]
names = {v: k for k, v in number.items()}
kind = lambda c: {0x15: "trap", 0x16: "spell"}.get(word[c] >> 20 & 31, "monster")
of_kind = lambda c: word[c] >> 18 & 3
konami = lambda c: u16(0x99A66 + 2 * (c - 1))
recipes = collections.defaultdict(list)
for first, count in ((0xC42EF0, 59), (0xC430C8, 4)):
    for at in range(first, first + 8 * count, 8):
        recipes[u16(at)].append([u16(at + 2 * k) for k in (1, 2, 3) if u16(at + 2 * k)] if first == 0xC430C8 else [u16(at + 2), u16(at + 4)])


def build(image, opponent):
    emulator.ROM = image
    g = G()
    g.w(0x3000040, struct.pack("<I", 99 + opponent))
    g.w(0x3000290, struct.pack("<I", CAMPAIGN))
    g.call(BUILD, opponent)
    card = lambda at: struct.unpack("<H", g.r(at, 2))[0] & 0x7FFF
    main = [card(PLAYER + 0x924 + 8 * i) for i in range(g.r(PLAYER + 3, 1)[0])]
    fusion = [card(PLAYER + 0xE24 + 8 * i) for i in range(g.r(PLAYER + 5, 1)[0])]
    return collections.Counter(main), collections.Counter(fusion), g.r(NOTES, 4)


rows, failed = [], 0
decks = {d["opponent"]: d for d in tomllib.loads((HERE / "campaign_decks.toml").read_text("utf-8"))["deck"]}
assert sorted(decks) == list(range(1, 29))
for o, d in sorted(decks.items()):
    main, fusion, notes = build(rom, o)
    old_main, old_fusion, old_notes = build(original, o)
    listed = {g: collections.Counter({number[c]: n for c, n in d.get(g, {}).items()}) for g in ("monsters", "spells", "traps", "fusion")}
    has = {konami(c) for c in main}
    several = [c for c, n in main.items() if n > 1 and names[c] in d.get("exceptions", [])]
    checks = {
        "cards": all(c in names and konami(c) for c in [*main, *fusion]),
        "list": main == listed["monsters"] + listed["spells"] + listed["traps"] and fusion == listed["fusion"],     # so no fillers
        "groups": all(kind(c) == k for g, k in (("monsters", "monster"), ("spells", "spell"), ("traps", "trap"), ("fusion", "monster")) for c in listed[g]),
        "size": 40 <= sum(main.values()) <= 60 and sum(fusion.values()) <= 20,
        "copies": max((main + fusion).values()) <= 3 and len(several) == len(d.get("exceptions", [])),
        "fusion": all(any(all(m in has for m in r) for r in recipes[konami(c)]) and "Polymerization" in d["spells"] for c in fusion)
                  and all(of_kind(c) == 2 for c in fusion) and not any(kind(c) == "monster" and of_kind(c) == 2 for c in main),
        "ritual": all((s in d["spells"]) == (m in d["monsters"]) for s, m in RITUALS.items()),
        "strategy": notes == old_notes and rom[TABLE + 12 * o + 8:TABLE + 12 * o + 12] == original[TABLE + 12 * o + 8:TABLE + 12 * o + 12],
    }
    failed += not all(checks.values())
    size = [sum(listed[g].values()) for g in ("monsters", "spells", "traps")]
    copies = collections.Counter(main.values())
    print(o, *size, "=", sum(main.values()), "+", sum(fusion.values()), "PASS" if all(checks.values()) else [k for k, v in checks.items() if not v])
    rows.append((o, size, main, fusion, copies, d, checks))
print("campaign decks:", "all 28 PASS" if not failed else f"{failed} FAILED")
if len(sys.argv) > 2:
    import re
    who = dict(re.findall(r"opponent = (\d+) +# ([^:]+):", (HERE / "campaign_decks.toml").read_text("utf-8")))
    out = ["# WCT2004: validation of the 28 campaign decks", "", "Written by `cards/tests/campaign_decks.py`. It lets the patched game build each deck with its own routine and compares",
           "the result with `cards/campaign_decks.toml`. This shows that the decks are complete and possible, **not** that the computer plays them well.", "",
           "| No. | Opponent | Monsters | Spells | Traps | Main | Fusion Deck | Cards x3 / x2 / x1 | " + " | ".join(rows[0][6]) + " | Status |", "|" + "---|" * (9 + len(rows[0][6]))]
    for o, size, main, fusion, copies, d, checks in rows:
        out.append(f"| {o} | {who[str(o)]} | " + " | ".join(map(str, size)) + f" | {sum(main.values())} | " + (", ".join(f"{n}x {names[c]}" for c, n in fusion.items()) or "-")
                   + f" | {copies[3]} / {copies[2]} / {copies[1]} | " + " | ".join("ok" if v else "**BAD**" for v in checks.values()) + f" | {'PASS' if all(checks.values()) else '**FAIL**'} |")
    out += ["", "* **cards:** every card has a record and a Konami ID in the ROM. **list:** the game built exactly the list; there are no fillers.", "* **groups:** monsters, Spells and Traps are what the list says. **size:** 40-60 and at most 20. **copies:** at most 3; more than one of a power card only where named below.",
            "* **fusion:** the materials are in the deck, by the ROM's own table, and Polymerization too. **ritual:** Ritual Monster and Ritual Spell go together. **strategy:** the computer's strategy setting is the original one.", "",
            "## Rituals and deliberate exceptions", "", "| Opponent | Ritual | More than one copy of a power card |", "|---|---|---|"]
    for o, _, main, _, _, d, _ in rows:
        r = [f"{d['monsters'][m]}x {m} with {d['spells'][s]}x {s}" for s, m in RITUALS.items() if s in d["spells"]]
        e = [f"{main[number[c]]}x {c}" for c in d.get("exceptions", [])]
        if r or e:
            out.append(f"| {who[str(o)]} | {', '.join(r) or '-'} | {', '.join(e) or '-'} |")
    open(sys.argv[2], "w", encoding="utf-8").write("\n".join(out) + "\n")
sys.exit(failed)
