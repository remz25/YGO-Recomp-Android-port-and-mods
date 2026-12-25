#!/usr/bin/env python3
"""Puts the Expanded Championship into your own ROM of Yu-Gi-Oh! Worldwide Edition (USA).

    python3 worldwide/make_wwe.py worldwide_edition.gba expanded.gba

Needs hack/wwe.bin (hack/build.sh) and expanded.toml. The ROM is yours to supply; neither it nor the result may be passed on.
"""
import added_cards
import hashlib, os, re, struct, sys, textwrap, tomllib

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(1, os.path.join(HERE, "../cards"))
import make_patch
sys.path.insert(1, os.path.join(HERE, "../gba"))
import make_gba
import animations, boxes, stats
import opponents
CODE, DATA, END = 0xBC0000, 0xBD0000, 0xBE0000
THUMBS = 0xD10000                                                   # pictures.c too
FRAME = 0xD00000                                                    # hack/stubs.s knows it too
IDS, NUMBERS, STATS, NAMES, CARDS = 0x833C80, 0x8355FC, 0x832B84, 0x385524, 1086
# The person who speaks, as the game's own dialogues number the pictures.
ACTOR = {"Kaiba Seto": 1, "Bandit Keith": 7, "Maximillion Pegasus": 8, "Rare Hunter": 13, "Weevil Underwood": 17, "Rex Raptor": 19, "Mako Tsunami": 21,
         "Bakura Ryou": 24, "Marik Ishtar": 28, "Ishizu Ishtar": 34, "announcer": 35}
SPEECHES = [  # in the order of the enum in wwe.c
    "Attention, duelists! The Grand Championship begins this week! Eight duelists, two groups and one final. Open the Weekly Overview with SELECT and take part by Saturday!",
    "Attention, duelists! Today is the last day of the Grand Championship! Whatever is not played today is lost. Press SELECT on the map to go there!",
    "The Grand Championship is over. You did not play all your matches in time, so another duelist took the title. The next one begins in a few weeks!",
    "Welcome to the Grand Championship!",
    "The group matches are over, and you go on to the semi-finals! From now on, whoever loses is out!",
    "The group matches are over. This time you did not finish among the first two of your group. Come back to the next Grand Championship!",
    "What a semi-final! You are in the final of the Grand Championship! There, the first to win two duels takes it all!",
    "We have a new Grand Champion, and it is YOU! Congratulations! Choose one of the packs open to you as your prize!",
    "The final is over. Second place in the Grand Championship is an honor, too! Come back and take the title next time!",
    "You are out in the semi-final. Third place among eight strong duelists! Come back to the next Grand Championship!",
    "You still have a pack coming to you! Here it is.",
    "Your last duel of the Grand Championship was interrupted before it was over. It will be played again.",
]


def patch(rom):
    u16 = lambda a: struct.unpack_from("<H", rom, a)[0]
    u32 = lambda a: struct.unpack_from("<I", rom, a)[0]
    text = lambda a: rom[a & 0xFFFFFF:rom.index(b"\0", a & 0xFFFFFF)].decode("latin1").strip()
    if hashlib.sha1(rom).hexdigest() != "53d4ae06d1b605f8925c53d6c585478d73ff55c0": sys.exit("This is not the USA ROM of Worldwide Edition, or it was changed.")
    rom = bytearray(rom)
    if bytes(rom[CODE:END]).strip(b"\0\xff"): sys.exit("The space for the code is not free.")
    number = {}
    for n in range(CARDS, 0, -1): number[text(NAMES + 64 * n)] = n
    same = {}
    for n in range(1, CARDS + 1): same.setdefault(text(NAMES + 64 * n).lower(), []).append(n)
    stats.lay(rom, same)
    new, free = added_cards.add(rom, tomllib.load(open(os.path.join(HERE, "convergence.toml"), "rb")))
    number.update(new)
    duelists = [text(u32(0x22FD04 + 24 * k + 4)) for k in range(24)]
    config = tomllib.load(open(os.path.join(HERE, "expanded.toml"), "rb"))

    # ---- data, laid out as `Data` in wwe.c ----
    blob, fixes = bytearray(), []
    pool = bytearray()
    HEAD = 8 + 16 * 36 + 4 * 24 + 24 + 12 + 4 + 12

    def put(b):                                                     # -> address
        while len(pool) % 4: pool.append(0)
        at = len(pool); pool.extend(b)
        return 0x8000000 + DATA + HEAD + at
    string = lambda s: put(s.encode("latin1") + b"\0")

    def card(name):
        if name not in number: sys.exit(f"No card is called {name!r}.")
        return number[name]

    def speech(actor, words):                                       # 36 letters a line, 3 lines a window
        lines = textwrap.wrap(words, 34)
        t = f"$y(0,52)$b(10)$a(1,{ACTOR[actor]})$g(1,{'R' if actor == 'announcer' else 'L'},1)$fib$i$g(1,c,{35 if actor == 'announcer' else 25})$o(1)$t1"
        for i, line in enumerate(lines): t += ("$c$p  " if i and i % 3 == 0 else "") + line + " " + ("$n" if i % 3 != 2 and i + 1 < len(lines) else "")
        return string(t + "$c$fot")

    def field(name):                                                # the game's own picture 0 with our 32x32 pixels and colours
        from PIL import Image
        for d in ("fields", "../cards/shadow/fields"):
            f = os.path.join(HERE, d, name + ".png")
            if os.path.exists(f): break
        image = Image.open(f).convert("RGB")
        if image.size != (32, 32) or len(image.getcolors()) > 15: sys.exit(f"{name}: 32x32 pixels in 15 colours at most.")
        colours = sorted({c for _, c in image.getcolors()})
        p = bytearray(rom[0x9B4164:0x9B43DC])
        struct.pack_into("<16H", p, 8, *([0] + [r >> 3 | g >> 3 << 5 | bl_ >> 3 << 10 for r, g, bl_ in colours] + [0] * 15)[:16])
        for i in range(1024):
            x, y = i % 32, i // 32
            at = 0x30 + 32 * (y // 8 * 4 + x // 8) + y % 8 * 4 + x % 8 // 2
            v = colours.index(image.getpixel((x, y))) + 1
            p[at] = p[at] & (0x0F if x & 1 else 0xF0) | (v << 4 if x & 1 else v)
        return put(bytes(p))

    city = tomllib.load(open(os.path.join(HERE, "city.toml"), "rb"))
    speeches = [speech("announcer", s) for s in [*SPEECHES, city["ladder"]["step"], city["ladder"]["done"], *(q.get("says", "") for q in city["rank"])]]
    if len(city["rank"]) != 8: sys.exit("8 ranks are needed.")
    bosses = b""
    if len(config["boss"]) > 16: sys.exit("16 bosses at most.")
    limit = opponents.limits(rom)
    for b in config["boss"]:
        for c, n in b["deck"].items():
            if c in opponents.NOT_FOR_IT: sys.exit(f"{b['name']}: the computer cannot handle {c}.")
            if n > (limit(card(c)) if number[c] <= CARDS else 3): sys.exit(f"{b['name']}: {n} x {c}; the game would throw out all of them.")
        k = duelists.index(b["duelist"])
        cards = [card(c) for c, n in b["deck"].items() for _ in range(n)]
        own = [card(c) for c in b.get("fusion", [])]
        if not {*own, *(card(c) for c in b["convergence"])} <= set(new.values()) - {new["Toon Kingdom"]}: sys.exit(f"{b['name']}: fusion and convergence are for Convergence Monsters.")
        fusion = [c for c in b["deck"] if u32(added_cards.NEW + 4 * number[c]) >> 18 & 3 == 2 and u32(added_cards.NEW + 4 * number[c]) >> 20 & 31 < 21]
        main = len(cards) - sum(b["deck"][c] for c in fusion)
        if not 40 <= main <= 60: sys.exit(f"{b['name']}: {main} cards in the deck; 40 to 60 are needed. Fusion Monsters: {fusion}")
        ids = lambda l: put(struct.pack(f"<{len(l) + 1}H", *l, 0))
        bosses += struct.pack("<4BHxx7I", 1, k, u8_deck(rom, k), 0x6B, number[b["field"]], field(b["look"]), string(b["name"]), string(b["title"]), string(b["pack"]),
                              ids(cards + own), ids([card(c) for c in b["theme"]]), ids([card(c) for c in b.get("convergence", [])]))
        speeches += [speech(b["duelist"], b[w]) for w in ("intro", "beaten", "wins", "draw", "again", "friend")]
    table = put(struct.pack(f"<{len(speeches)}I", *speeches))
    names = [string(n) for n in duelists]
    lists = [0] + [put(struct.pack(f"<{len(c) + 2}H", play, *c, 0)) for _, (c, play) in sorted(opponents.read(rom, number, config["boss"]).items())]
    head = struct.pack("<I4B", 0x44455857, config["wins"], config["weeks"], len(config["boss"]), 0) + bosses.ljust(16 * 36, b"\0")
    head += struct.pack("<24I", *names) + bytes([0] + [config["strength"][n] for n in duelists[1:]]) + struct.pack("<3I", table, len(speeches), put(struct.pack(f"<{len(lists)}I", *lists)))
    head += struct.pack("<I", put(city_data(rom, city, config, number, new, duelists, card, ids, string, put)))
    starters = tomllib.load(open(os.path.join(HERE, "starter_decks.toml"), "rb"))["deck"]
    for d in starters:
        l = {**d["monsters"], **d["spells"], **d["traps"]}
        if sum(l.values()) != 40 or len(starters) != 3: sys.exit(f"{d['name']}: {sum(l.values())} cards; 40 are needed, and 3 decks.")
        for c, n in l.items():
            if n > (limit(card(c)) if number[c] <= CARDS else 3): sys.exit(f"{d['name']}: {n} x {c} are more than the rules allow.")
        head += struct.pack("<I", ids([card(c) for c, n in [*l.items(), *d["fusion"].items()] for _ in range(n)]))
    assert len(head) == HEAD
    blob = head + bytes(pool)
    if DATA + len(blob) > END: sys.exit("Too much data.")
    rom[DATA:DATA + len(blob)] = blob

    # ---- code and the jumps to it ----
    code = open(os.path.join(HERE, "hack", "wwe.bin"), "rb").read()
    rom[CODE:CODE + len(code)] = code
    day_begins, map_step, map_chosen, map_duel_over, make_deck, make_our_pack, new_game, speech_, background = struct.unpack_from("<9I", code)
    (menu_actions, fusion_action, arrived, idle, list_for, monster_with_bonus, new_turn, may_act, destroy_card, battle, won_battle, resolve, stein, trade_card, *rest) = struct.unpack_from("<40I", code, 36)

    def pointer(at, old, new):
        assert u32(at) == old, hex(at)
        struct.pack_into("<I", rom, at, new)
    pointer(0x230430, 0x800A34D, day_begins)
    pointer(0x230470, 0x800A34D, day_begins)
    pointer(0x23043C, 0x800A8D9, map_step)
    pointer(0x230494, 0x800BCCD, map_chosen)
    pointer(0x2303C4, 0x800C3B1, map_duel_over)

    stubs = [0x87408]                                               # a routine nothing calls: room for jumps that reach far
    end = 0x87408 + 488

    def far(to):
        at = stubs[0]; stubs[0] += 8
        assert stubs[0] <= end
        struct.pack_into("<HHI", rom, at, 0x4B00, 0x4718, to)       # ldr r3, [pc]; bx r3
        return at

    def bl(at, to): d = to - at - 4; return struct.pack("<HH", 0xF000 | d >> 12 & 0x7FF, 0xF800 | d >> 1 & 0x7FF)

    def call(at, old, to):
        assert bytes(rom[at:at + 4]) == bl(at, old), hex(at)
        rom[at:at + 4] = bl(at, to)
    call(0x6B2A0, 0x6909C, far(make_deck))
    ours = far(make_our_pack)
    call(0x75E94, 0x75944, ours); call(0x75F0E, 0x75944, ours)
    begin = far(new_game)
    call(0x771E0, 0x8AB24, begin); call(0x872EA, 0x8AB24, begin)
    # ldr r1, =texts; ldrh r4, [r4]; lsls r0, r4, #2; adds r0, r0, r1; ldr r2, [r0]  ->  the text's address from our routine
    assert u16(0x3E2C) == 0x8824 and u16(0x3E2E) == 0x00A0 and u16(0x3E32) == 0x6802, "texts"
    rom[0x3E2A:0x3E34] = struct.pack("<H", 0x8820) + bl(0x3E2C, far(speech_)) + struct.pack("<HH", 0x1C02, 0x46C0)
    # ldr r1, =pictures; lsls r0, r4, #2; adds r0, r0, r1; ldr r3, [r0]  ->  the duel field's picture from our routine
    assert u16(0x731B0) == 0x00A0 and u16(0x731B4) == 0x6803, "fields"
    rom[0x731AE:0x731B6] = struct.pack("<H", 0x1C20) + bl(0x731B0, far(background)) + struct.pack("<H", 0x1C03)

    # which background a Field Spell has: Toon Kingdom has one too
    assert rom[0x39752:0x39756] == bl(0x39752, 0x8011830)
    rom[0x39752:0x39756] = bl(0x39752, far(rest[11]))
    # ---- Convergence Summoning, hack/converge.c ----
    first = min(new.values())
    assert first == 1087 and new["Toon Kingdom"] == 1113 and new["Blazewing Emperor"] == 1114 and len(new) == 58 and u32(0xC00000 + 4 * first) >> 18 & 3 == 2, "converge.c: FIRST_CARD, CARDS, STATS, TOON_KINGDOM, COLLECTION"
    assert sorted(n for c, n in number.items() if ("Toon" in c or "Manga" in c) and c not in ("Toon World", "Toon Kingdom")) == [608, 609, 610, 611, 801], "converge.c: is_toon"

    def calls(old, to, count):                                      # every call of a routine goes to ours, which calls it itself
        there = far(to)
        places = [a for a in range(0xC0, added_cards.CODE_END, 2) if bytes(rom[a:a + 4]) == bl(a, old)]
        assert len(places) == count, (hex(old), len(places))
        for a in places: call(a, old, there)
    assert [new[c] for c in OTHERS] == list(range(1129, 1145)) and [number[c] for c in ("Bone Mouse", "Clown Zombie", "Skull Servant")] == [840, 859, 1075], "converge.c: ARCANE_SUPPRESSION ..."
    calls(0x578FC, menu_actions, 1)
    calls(0x56CD8, fusion_action, 1)
    calls(0x4F3D8, idle, 1)
    call(0x64190, 0x4F328, far(arrived))
    calls(0x50C88, list_for, 49)
    calls(0x140F8, monster_with_bonus, 17)
    calls(0x16898, new_turn, 1)
    calls(0x57108, may_act, 1)
    calls(0x385A8, destroy_card, 31)
    calls(0x249E8, battle, 4)
    call(0x22098, 0x53724, far(won_battle))
    call(0x58CF8, 0x6164C, far(rest[15]))                           # Radiant Aegis Knight: the player's cursor for a target,
    call(0x66766, 0x6640C, far(rest[16]))                           # and whom each of the computer's monsters would attack
    # the other added cards
    call(0x20B14, 0x264D0, far(rest[17])); call(0x2176C, 0x264D0, far(rest[17]))       # a card of the field goes to the Graveyard, or is Tributed
    call(0x21E02, 0x264D0, far(rest[24]))                           # or it lost a battle
    call(0x28BD4, 0x948E4, far(rest[18]))                           # the call of an effect: whose it is
    call(0x50812, 0x64864, far(rest[19]))                           # the summon of all 16 Ritual Spell Cards
    for a in (0x35524, 0x6B9D2, 0x6D23E): call(a, 0x3539C, far(rest[21]))              # may a card of the hand be activated?
    calls(0x3539C, rest[20], 12)                                    # and one elsewhere?
    call(0x6BE6E, 0x6B6DC, far(rest[23]))                           # the computer's Spell Cards
    call(0x771E8, 0xE4C8, far(rest[25]))                            # the deck a new game gives
    # link trade: adds r0, r1, r2; ldrh r3, [r0] (the card chosen)
    assert u16(0x92B08) == 0x1888 and u16(0x92B0A) == 0x8803, "trade"
    rom[0x92B08:0x92B0C] = bl(0x92B08, far(trade_card))
    # their frame in black and crimson: the Fusion frame is the same as in the 2004 game, so its tool makes the copy
    make_patch.FUSION_FRAME = 0x96A7F0
    colours = tomllib.load(open(os.path.join(HERE, "../cards/cards.toml"), "rb"))["convergence_frame"]
    copy = make_patch.frame(rom, colours, 0)[20:]
    assert not bytes(rom[FRAME:FRAME + len(copy)]).strip(b"\0\xff") and free < FRAME
    rom[FRAME:FRAME + len(copy)] = copy
    for a, to in zip((0x1012C, 0x7096C, 0x70ACC, 0x74878, 0x91278), rest[:5]):
        load, there = u16(a), stubs[0]
        assert load >> 11 == 9 and u32((a + 4 & ~3) + 4 * (load & 255)) == 0x896A7F0, hex(a)
        far(to); struct.pack_into("<HH", rom, there, 0x4800, 0x4700)    # by r0: r3 may be in use
        rom[a:a + 4] = bl(a, there)
    # ---- pictures on the small cards, hack/pictures.c ----
    PALETTE_AT, last = added_cards.NEW_PALETTES, max(new.values())
    make_gba.PALETTES, make_gba.PICTURES = PALETTE_AT, added_cards.NEW_PICTURES
    thumbs = b"".join(make_gba.thumb(rom, n) for n in range(1, last + 1))
    assert last == 1144 and not bytes(rom[THUMBS:THUMBS + len(thumbs)]).strip(b"\0\xff"), "pictures.c: CARDS, THUMBS"
    rom[THUMBS:THUMBS + len(thumbs)] = thumbs
    for at, there, to in ((0x74E94, "0004020c", rest[5]), (0x74FC0, "0004030c", rest[6]), (0x73B80, "10b512040004000c", rest[7]), (0x89C08, "f0b50904090c1204", rest[8]), (0x896B0, "f0b5474680b40024", rest[10])):
        there = bytes.fromhex(there)
        assert rom[at:at + len(there)] == there, hex(at)
        rom[at:at + 8] = bytes.fromhex("004b1847") + struct.pack("<I", to)
    assert rom[0x8A12C:0x8A13C].hex() == "f0b557464e464546e0b481b009040c0c"
    rom[0x8A12C:0x8A13C] = bytes.fromhex("08b4024b9c4608bc6047c046") + struct.pack("<I", rest[9])      # push {r3}; ldr r3, [pc, #8]; mov r12, r3; pop {r3}; bx r12
    # The effect table is sorted by ID and searched by halves. Ours have the highest IDs: they go behind the others, at a new place.
    EFFECTS, COUNT = 0x232BF4, 425
    ids = [u16(added_cards.NEW_NUMBERS + 2 * n) for n in sorted(new.values())]
    assert ids == sorted(ids) and ids[0] > u32(EFFECTS + 24 * COUNT - 24)
    plain = {u16(added_cards.NEW_NUMBERS + 2 * new[c]) for c in OTHERS if "effect" not in OTHERS[c]}
    spells = {u16(added_cards.NEW_NUMBERS + 2 * new[c]) for c in OTHERS if "attribute" not in OTHERS[c]}
    ids = [u16(added_cards.NEW_NUMBERS + 2 * number[c]) for c in ("Bone Mouse", "Clown Zombie")] + [i for i in ids if i not in plain]
    yami = [u32(EFFECTS + 24 * i) for i in range(COUNT)].index(0x14E)                          # Toon Kingdom is a Field Spell and resolves like Yami
    kingdom = u16(added_cards.NEW_NUMBERS + 2 * new["Toon Kingdom"])
    assert kingdom == 0x71A and added_cards.NEW_NUMBERS == 0xC01400, "wwe.c: TOON_KINGDOM_ID, card_id"
    entries = [struct.unpack_from("<6I", rom, EFFECTS + 24 * i) for i in range(COUNT)]
    entries += [(i, u32(EFFECTS + 24 * yami + 4) if i == kingdom else resolve, 0, rest[22] if i in spells else 0, 0, 0) for i in ids]
    entries.sort()
    assert len({e[0] for e in entries}) == COUNT + len(ids)
    table = b"".join(struct.pack("<6I", *e) for e in entries)
    free = free + 3 & ~3
    assert not bytes(rom[free:free + len(table)]).strip(b"\0\xff")
    rom[free:free + len(table)] = table
    at = free + 24 * [e[0] for e in entries].index(0x1A3) + 12      # Cyber-Stein's condition
    assert u32(at - 12) == 0x1A3
    pointer(at, 0x8035C39, stein)
    where, by = added_cards.literals(rom)
    assert len(where[0x8000000 + EFFECTS]) == 11
    for p in where[0x8000000 + EFFECTS]: pointer(p, 0x8000000 + EFFECTS, 0x8000000 + free)
    free += len(table)
    assert u16(0x53B60) == 0x24D4 and u16(0x53B62) == 0x0064        # movs r4, #212; lsls r4, #1: the last place
    rom[0x53B60:0x53B62] = struct.pack("<H", 0x2400 | (COUNT + len(ids)) // 2)          # places in pairs: with an even number it may look at one behind them, which is 0
    free += 4                                                       # stays 0
    # The Spells the computer tries one after the other when it cannot win the battle as things stand: Toon Kingdom before the other Field Spells.
    TRIED, TRY = 0x175194, 53
    assert u16(TRIED + 10) == 0x149 and len(where[0x8000000 + TRIED]) == 1 and u16(0x6C3FC) == 0x2800 | TRY - 1
    tried = free + 3 & ~3
    rom[tried:tried + 2 * TRY + 2] = rom[TRIED:TRIED + 10] + struct.pack("<H", kingdom) + rom[TRIED + 10:TRIED + 2 * TRY]
    pointer(by[0x6C3DC], 0x8000000 + TRIED, 0x8000000 + tried)
    rom[0x6C3FC:0x6C3FE] = struct.pack("<H", 0x2800 | TRY)
    free = tried + 2 * TRY + 2
    # Supreme General attacks twice like Hayabusa Knight: the two places that ask for the knight get a list of IDs in which he is one.
    twice = free + 3 & ~3
    size = 2 * (max(new.values()) + 1)
    rom[twice:twice + size] = rom[added_cards.NEW_NUMBERS:added_cards.NEW_NUMBERS + size]
    struct.pack_into("<H", rom, twice + 2 * new["Supreme General, World Conqueror"], 0x538)
    for a in (0x582EE, 0x59BAC): pointer(by[a], 0x8000000 + added_cards.NEW_NUMBERS, 0x8000000 + twice)
    # ---- animations of the key cards ----
    effect_table = u32(min(where[0x8000000 + EFFECTS])) - 0x8000000
    rom = animations.lay(rom, effect_table, COUNT + len(ids), {**number, **new}, lambda n: u16(added_cards.NEW_NUMBERS + 2 * n), *rest[12:15])
    def picture(old, new):                                          # the deck boxes: behind the animations
        assert len(where[old]) == 1, hex(old)
        for p in where[old]: pointer(p, old, new)
    boxes.lay(rom, BOXES, [d["box"] for d in starters], picture)
    return bytes(rom)


BOXES = 0x13F8000                                                   # the pictures of the three deck boxes; to 0x1400000, where the card pictures begin
SOURCE = {c["name"]: c for c in tomllib.load(open(os.path.join(HERE, "../cards/cards.toml"), "rb"))["card"]}
OTHERS = {c: SOURCE[c] for c in tomllib.load(open(os.path.join(HERE, "convergence.toml"), "rb"))["others"]}


def in_packs(rom):
    """-> card number -> rank, 0 the rarest to 7, of every card in the game's own packs (0x23D298: 8 lists for each pack)"""
    out = {}
    for i in range(32):
        pack = struct.unpack_from("<I", rom, 0x23D298 + 8 * i)[0]
        if pack >> 24 != 8: continue
        for k in range(8):
            at, n = struct.unpack_from("<2I", rom, (pack & 0xFFFFFF) + 8 * k)
            if at >> 24 != 8: continue
            for c in struct.unpack_from(f"<{n}H", rom, at & 0xFFFFFF):
                if c < 0x7D0: c = struct.unpack_from("<H", rom, NUMBERS + 2 * c)[0]; out[c] = min(out.get(c, 9), k)
    return out


def city_data(rom, city, config, number, new, duelists, card, ids, string, put):
    """city.toml as `City` in hack/city.c"""
    rare = in_packs(rom)
    stat = lambda n: struct.unpack_from("<I", rom, added_cards.NEW + 4 * n)[0]
    kind = lambda n: stat(n) >> 20 & 31                             # 1 to 20 a monster's Type, 21 Trap, 22 Spell
    plain = lambda n: 1 <= kind(n) <= 20 and stat(n) >> 18 & 3 < 2
    TYPES, ATTRIBUTES = added_cards.TYPES, added_cards.ATTRIBUTES
    lists = {}
    for d in tomllib.load(open(os.path.join(HERE, "opponents.toml"), "rb"))["deck"]: lists[d["duelist"]] = d["list"]       # the last one is the strongest
    single = {n for n in rare if number.get(struct.unpack_from("64s", rom, NAMES + 64 * n)[0].split(b"\0")[0].decode("latin1").strip()) == n}       # one of each name
    some = lambda f: [n for n in sorted(single) if f(n)]
    p = city["points"]
    first = [p[k] for k in ("win", "boss_first", "boss_again", "challenge_first", "challenge_again", "match", "title", "ladder", "ladder_done", "friend", "collection")]
    packs, shop = {}, b""
    for q in city["pack"]:
        l = some(lambda n: kind(n) == {"Trap": 21, "Spell": 22}[q["kind"]] if "kind" in q else plain(n) and TYPES[kind(n) - 1] in q["types"])
        if len(l) < 10: sys.exit(f"{q['name']}: too few cards.")
        packs[q["name"]] = len(packs)
        shop += struct.pack("<2I2BH", string(q["name"]), ids(l), 0x6B, 0, q.get("price", city["shop"]["price"]))
    for i, b in enumerate(config["boss"]): shop += struct.pack("<2I2BH", string(b["pack"]), ids([card(c) for c in b["theme"]]), 0x6B, i + 1, city["shop"]["boss_price"])
    challenges = b""
    for q in city["challenge"]:
        rule, what = q.get("rule", ""), 0
        plainly = ["", "no Spells", "no Traps", "low Levels", "no Fusion Deck"]
        if rule in plainly: r = plainly.index(rule)
        elif rule in TYPES: r, what = 5, TYPES.index(rule) + 1
        elif rule in ATTRIBUTES: r, what = 6, ATTRIBUTES[rule]
        else: sys.exit(f"{q['name']}: no such rule: {rule}")
        if card(q["prize"]) in new.values(): sys.exit(f"{q['name']}: the prize must be a card of the game.")
        challenges += struct.pack("<2I4B4HB3x", string(q["name"]), string(q["text"]), duelists.index(q["duelist"]), lists[q["duelist"]], r, what,
                                  q.get("you", 0), q.get("foe", 0), card(q["start"]) if "start" in q else 0, card(q["prize"]), packs[q["pack"]])
    sets = b""
    for q in city["collection"]:
        if "cards" in q: l = [card(c) for c in q["cards"]]
        elif "type" in q: l = some(lambda n: plain(n) and TYPES[kind(n) - 1] == q["type"])
        elif "attribute" in q: l = some(lambda n: plain(n) and stat(n) >> 29 == ATTRIBUTES[q["attribute"]])
        elif "level" in q: l = some(lambda n: plain(n) and stat(n) >> 25 & 15 >= q["level"])
        elif "rare" in q: l = some(lambda n: rare[n] <= q["rare"])
        elif "convergence" in q: l = [n for n in new.values() if n <= 1128 and n != new["Toon Kingdom"]]
        else: l = [n for n in new.values() if n > 1128]
        lost = [n for n in l if n <= CARDS and n not in rare]
        if lost: sys.exit(f"{q['name']}: no pack holds {lost}")
        sets += struct.pack("<2I", string(q["name"]), ids(sorted(l)))
    if len(city["challenge"]) > 16 or len(city["collection"]) > 16: sys.exit("16 challenges and 16 collections at most.")
    steps = [next(i for i, b in enumerate(config["boss"]) if b["duelist"] == d) for d in city["ladder"]["order"]]
    if len(steps) != len(city["ladder"]["points"]) or len(steps) > 16: sys.exit("The ladder needs Life Points for each step.")
    out = bytes(first + [len(city["rank"]), len(city["challenge"]), len(packs) + len(config["boss"]), len(city["collection"]), len(steps)])
    out += struct.pack("<4I", put(b"".join(struct.pack("<IHxx", string(q["name"]), q["from"]) for q in city["rank"])), put(challenges), put(shop), put(sets))
    return out + bytes(steps).ljust(16, b"\0") + struct.pack("<16H", *city["ladder"]["points"], *[0] * (16 - len(steps)))


def u8_deck(rom, k): return rom[0x174316 + rom[0x1742E8 + 2 * k - 2]]   # the duelist's usual deck, which also chooses the music


if __name__ == "__main__":
    if len(sys.argv) != 3: sys.exit(__doc__)
    out = patch(open(sys.argv[1], "rb").read())
    open(sys.argv[2], "wb").write(out)
    print("written:", sys.argv[2])
