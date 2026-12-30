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
import animations, boxes, elements, stats
import sources
import opponents, opening, looks, portraits
CODE, CODE_LIMIT, DATA, END = 0xD60000, 0xDA0000, 0xBD0000, 0xC00000      # CODE: hack/wwe.ld
ICON = 0xD5FF00                                                    # the DIVINE icon of the duel, in front of CODE
OUT = 74 - 9 - 14                                                   # the routines of magician.c in `rest`
OPENING = 4 * 69                                                    # where hack/stubs.s lists the routines of the opening
THUMBS = 0xD10000                                                   # pictures.c too
FRAME = 0xD00000                                                    # hack/stubs.s knows it too
IDS, NUMBERS, STATS, NAMES, CARDS = 0x833C80, 0x8355FC, 0x832B84, 0x385524, 1086
# The person who speaks, as the game's own dialogues number the pictures.
ACTOR = {"Kaiba Seto": 1, "Bandit Keith": 7, "Maximillion Pegasus": 8, "Rare Hunter": 13, "Weevil Underwood": 17, "Rex Raptor": 19, "Mako Tsunami": 21,
         "Bakura Ryou": 24, "Marik Ishtar": 28, "Ishizu Ishtar": 34, "announcer": 35,
         "Strings": 23, "Duke Devlin": 10, "Shadi": 27, "Antiquarian": 37, "Atem": 38,
         "Joey Wheeler": 2, "Arkana": 12, "Tea Gardner": 14, "Espa Roba": 20, "Mai Valentine": 22, "Odion": 33}                                             # 37: the hooded figure in chains
STAKE_LOST = "You left an Underground Duel before it was over. Down there that counts as a defeat: your stake is gone!"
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
    if bytes(rom[DATA:END]).strip(b"\0\xff"): sys.exit("The space for the code is not free.")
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

    def speech(actor, words, place=10):                                       # 36 letters a line, 3 lines a window
        lines = textwrap.wrap(words, 34)
        t = f"$y(0,52)$b({place})$a(1,{ACTOR[actor]})$g(1,{'R' if actor == 'announcer' else 'L'},1)$fib$i$g(1,c,{35 if actor == 'announcer' else 25})$o(1)$t1"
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
    speeches = [speech("announcer", s) for s in [*SPEECHES, city["ladder"]["step"], city["ladder"]["done"], *(q.get("says", "") for q in city["rank"]), STAKE_LOST]]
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
                              ids([way("boss", b["name"])] + cards + own), ids([card(c) for c in b["theme"]]), ids([card(c) for c in b.get("convergence", [])]))
        speeches += [speech(b["duelist"], b[w]) for w in ("intro", "beaten", "wins", "draw", "again", "friend")]
    quests, more = quest_data(rom, config, duelists, card, ids, string, put, speech, len(speeches), limit, number, new, lambda k: u8_deck(rom, k)); speeches += more
    ACTOR.update(portraits.lay(rom))
    duels, masters, rivals, more = duel_data(rom, config, duelists, card, ids, string, put, speech, len(speeches), limit, number, new, lambda k: u8_deck(rom, k)); speeches += more
    happenings, more = events_data(rom, city, config, duelists, card, ids, string, put, speech, len(speeches), new, lambda k: u8_deck(rom, k)); speeches += more
    table = put(struct.pack(f"<{len(speeches)}I", *speeches))
    names = [string(n) for n in duelists]
    lists = [0] + [put(struct.pack(f"<{len(c) + 3}H", play, way("campaign", k), *c, 0)) for k, (c, play) in sorted(opponents.read(rom, number, config["boss"]).items())]
    for i, b in enumerate(config["boss"]): sources.note("boss", i, [card(c) for c in b["convergence"]])
    head = struct.pack("<I4B", 0x44455857, config["wins"], config["weeks"], len(config["boss"]), config["first_wins"]) + bosses.ljust(16 * 36, b"\0")
    head += struct.pack("<24I", *names) + bytes([0] + [config["strength"][n] for n in duelists[1:]]) + struct.pack("<3I", table, len(speeches), put(struct.pack(f"<{len(lists)}I", *lists)))
    looks.lay(rom, field, *(len(tomllib.load(open(os.path.join(HERE, n + ".toml"), "rb"))[k]) for n, k in (("masters", "master"), ("quests", "quest"), ("themed", "duel"))))
    whole = city_data(rom, city, config, number, new, duelists, card, ids, string, put, lambda n: field(n)) + quests + duels + struct.pack("<I", put(happenings)) + masters + struct.pack("<I", put(struct.pack("<2I", field("sanctuary"), field("skyscraper")))) + rivals + bytes(4)
    head_city, city_size = put(whole), len(whole)
    head += struct.pack("<I", head_city)
    starters = tomllib.load(open(os.path.join(HERE, "starter_decks.toml"), "rb"))["deck"]
    for d in starters:
        l = {**d["monsters"], **d["spells"], **d["traps"]}
        if sum(l.values()) != 40 or len(starters) != 3: sys.exit(f"{d['name']}: {sum(l.values())} cards; 40 are needed, and 3 decks.")
        for c, n in l.items():
            if n > (limit(card(c)) if number[c] <= CARDS else 3): sys.exit(f"{d['name']}: {n} x {c} are more than the rules allow.")
        head += struct.pack("<I", ids([card(c) for c, n in [*l.items(), *d["fusion"].items()] for _ in range(n)]))
    for i, d in enumerate(starters): sources.note("starter", i, [card(c) for c in {**d["monsters"], **d["spells"], **d["traps"], **d["fusion"]}])
    sources.note("test", 0, [n for n in range(1, CARDS + 1) if u16(0xC01400 + 2 * n) not in sources.TOKENS])
    names = {n: text(added_cards.ENGLISH + 64 * n) for n in range(1, max(new.values()) + 1)}
    cat = put(sources.catalogue(rom, put, string, ids, card, number, names, 0x953AC0, max(new.values()), width))
    at = head_city - 0x8000000 - DATA - HEAD; pool[at + city_size - 4:at + city_size] = struct.pack("<I", cat)
    assert len(head) == HEAD
    blob = head + bytes(pool)
    if DATA + len(blob) > END: sys.exit("Too much data.")
    rom[DATA:DATA + len(blob)] = blob

    # ---- code and the jumps to it ----
    code = open(os.path.join(HERE, "hack", "wwe.bin"), "rb").read()
    if len(code) > CODE_LIMIT - CODE: sys.exit("Too much code.")
    if bytes(rom[CODE:CODE_LIMIT]).strip(b"\0\xff"): sys.exit("The space for the code is not free.")
    rom[CODE:CODE + len(code)] = code
    day_begins, map_step, map_chosen, map_duel_over, make_deck, make_our_pack, new_game, speech_, background = struct.unpack_from("<9I", code)
    (menu_actions, fusion_action, arrived, idle, list_for, monster_with_bonus, new_turn, may_act, destroy_card, battle, won_battle, resolve, stein, trade_card, *rest) = struct.unpack_from("<115I", code, 36)

    def pointer(at, old, new):
        assert u32(at) == old, hex(at)
        struct.pack_into("<I", rom, at, new)
    pointer(0x230430, 0x800A34D, day_begins)
    pointer(0x230470, 0x800A34D, day_begins)
    pointer(0x23043C, 0x800A8D9, map_step)
    pointer(0x230494, 0x800BCCD, map_chosen)
    pointer(0x2303C4, 0x800C3B1, map_duel_over)
    for at, old, to in ((0x230338, 0x800CA69, rest[26]), (0x23040C, 0x800A031, rest[27]), (0x230388, 0x800DE89, rest[28])): pointer(at, old, to)       # tournaments, limitation tests, raids

    stubs = [0x87408]                                               # a routine nothing calls: room for jumps that reach far
    end = 0x87408 + 488
    def room_for(n):                                                # and when that is full, another one nothing calls or points to
        nonlocal end
        if stubs[0] + n > end and end == 0x87408 + 488: stubs[0], end = 0x86AC8, 0x86AC8 + 748
        assert stubs[0] + n <= end

    made = {}
    def far(to):
        if to in made: return made[to]
        room_for(8); at = made[to] = stubs[0]; stubs[0] += 8
        struct.pack_into("<HHI", rom, at, 0x4B00, 0x4718, to)       # ldr r3, [pc]; bx r3
        return at

    def far_keeping(to):                                            # far() costs r3; this one only r12
        room_for(16); at = stubs[0]; stubs[0] += 16
        assert at % 4 == 0
        struct.pack_into("<HHIII", rom, at, 0x4778, 0x46C0, 0xE59FC000, 0xE12FFF1C, to)      # bx pc; nop; ldr ip, [pc]; bx ip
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
    first, last_card = min(new.values()), max(new.values())
    called_ = lambda n: bytes(rom[added_cards.ENGLISH + 64 * n:added_cards.ENGLISH + 64 * n + 64]).split(b"\0")[0].decode("latin1")
    assert first == 1087 and new["Toon Kingdom"] == 1113 and new["Blazewing Emperor"] == 1114 and len(new) == 154 and new["Slifer the Sky Dragon"] == 1145 and new["Cyber Dragon"] == 1147 and new["Caius the Shadow Monarch"] == 1157 and new["The Winged Dragon of Ra"] == 1158 and new["Temporal Reversal"] == 1159 and new["Dark Magician of Chaos"] == 1160 and new["Dark Magical Circle"] == 1164 and new["Dragon Spirit of White"] == 1165 and new["Kaibaman"] == 1169 and new["Black Metal Dragon"] == 1170 and new["Red-Eyes Darkness Dragon"] == 1174 and new["Harpie Queen"] == 1175 and new["Harpie's Feather Rest"] == 1182 and new["Toon Dark Magician"] == 1183 and new["Comic Hand"] == 1185 and new["Dark Spirit's Mastery"] == 1191 and new["Dark Sanctuary"] == 1193 and new["Dark Spirit of Malice"] == 1196 and new["Red-Eyes Darkness Metal Dragon"] == 1197 and new["Luster Dragon #2"] == 1201 and new["The Flute of Summoning Dragon"] == 1206 and new["Spirit Reaper"] == 1211 and u32(0xC00000 + 4 * first) >> 18 & 3 == 2, "converge.c: FIRST_CARD, CARDS, STATS, TOON_KINGDOM, COLLECTION"
    assert sorted(n for c, n in number.items() if ("Toon" in c or "Manga" in c) and c not in new) == [608, 609, 610, 611, 612, 801], "toons.c: is_toon_card"

    def calls(old, to, count, far=far):                                      # every call of a routine goes to ours, which calls it itself
        there = far(to)
        places = [a for a in range(0xC0, added_cards.CODE_END, 2) if bytes(rom[a:a + 4]) == bl(a, old)]
        assert len(places) == count, (hex(old), len(places))
        for a in places: call(a, old, there)
    assert [new[c] for c in OTHERS] == list(range(1129, 1145)) and [number[c] for c in ("Bone Mouse", "Clown Zombie", "Skull Servant", "Mask of Weakness", "Enchanted Javelin", "Magic Cylinder")] == [840, 859, 1075, 381, 831, 879], "converge.c: ARCANE_SUPPRESSION ..."
    calls(0x578FC, menu_actions, 1)
    calls(0x56CD8, fusion_action, 1)
    calls(0x4F3D8, idle, 1); calls(0x28CF4, rest[OUT + 49], 1)
    call(0x64190, 0x4F328, far(arrived))
    calls(0x50C88, list_for, 49)
    calls(0x140F8, monster_with_bonus, 17)
    calls(0x33948, rest[OUT + 9], 7)                                 # may this Equip Card be put on that monster? Black Metal Dragon, hack/joey.c
    for a in (0x35A34, 0x35A3E, 0x39324, 0x39330, 0x154CC, 0x154D6): call(a, 0x11A54, far(rest[OUT + 10]))      # Harpie Ladies on the field, for Elegant Egotist and Harpie's Pet Dragon: hack/mai.c
    assert rom[0x15344:0x15348] == struct.pack("<HH", 0x8801, 0x480E) and u32(0x15380) == 0x267
    assert rom[0x63B68:0x63B6C] == struct.pack("<HH", 0x07D0, 0x2800)
    rom[0x63B68:0x63B6C] = bl(0x63B68, far(rest[OUT + 13])); call(0x63B82, 0x66048, far(rest[OUT + 14]))        # in which position it comes: hack/mai.c
    rom[0x15344:0x15348] = bl(0x15344, far(rest[OUT + 12]))           # what a monster gives itself: hack/stubs.s
    assert [n for n in range(1, last_card + 1) if "Harpie" in called_(n)] == [675, *range(680, 685), 1175, 1176, 1178, 1180, 1181, 1182] and [number[c] for c in ("Cyber Shield", "Elegant Egotist")] == [317, 909], "mai.c: is_harpie_card"
    calls(0x16898, new_turn, 1)
    # ---- Destiny Board and the Dark Spirits, hack/bakura.c ----
    call(0x5CA7C, 0x1219C, far(rest[OUT + 27])); call(0x5CAB0, 0x53840, far(rest[OUT + 28]))          # the End Phase: is there a zone for the next message? and which it is
    calls(0x28F00, rest[OUT + 29], 2)                                # are all five there?
    calls(0x11F9C, rest[OUT + 30], 12)                               # may this monster be Tributed?
    for i, old, to in ((2, 0x8058805, 31), (3, 0x8059071, 32), (4, 0x80594E9, 33), (5, 0x8059579, 34)): pointer(0x235444 + 4 * i, old, rest[OUT + to])      # the steps of an attack
    for i in range(50):                                             # the game's list of limited cards forbids numbers of cards it never had, 0x76D among them: that is Dark Spirit of Malice
        at = opponents.LIMITS + 4 * i
        if 0x700 <= u16(at) < 0x780: assert u16(at + 2) == 0; struct.pack_into("<H", rom, at + 2, 3)
    call(0x6C420, 0x6B6DC, far(rest[OUT + 37]))                      # the equips of the computer
    call(0x57C98, 0x3334C, far(rest[OUT + 36]))                      # A on a Graveyard
    call(0x6CC56, 0x1219C, far(rest[OUT + 35]))                      # the computer wants to Set a card
    assert u16(0x25B8C) == 0xE2F8 and rom[0x25B48:0x25B4C] == bl(0x25B48, far(fusion_action)); struct.pack_into("<H", rom, 0x25B8C, 0xE000 | (0x25B48 - 0x25B8C - 4) >> 1 & 0x7FF)      # Activate, elsewhere than in the hand or on the field: the Graveyard, by the way of Fusion
    assert [number[c] for c in ("Destiny Board", 'Spirit Message "I"', 'Spirit Message "L"', 'Spirit Message "N"', 'Spirit Message "A"', "Dark Necrofear", "Yami")] == [68, 364, 365, 366, 367, 503, 991], "converge.c: BOARD"
    calls(0x6710, rest[OUT + 45], 1); calls(0x5238, rest[OUT + 46], 2); calls(0x66B4, rest[OUT + 47], 2, far_keeping); calls(0x6D0C, rest[OUT + 48], 3)      # the map: hack/vagabonds.c
    call(0x6B542, 0x67B44, far(rest[OUT + 43]))                      # the limits, for the computer's deck: hack/rival.c
    # ---- Toons, hack/toons.c ----
    calls(0x11B98, rest[OUT + 15], 7)                                # is Toon World there? Toon Kingdom too
    calls(0x124A4, rest[OUT + 16], 2)                                # has this player a Toon?
    call(0x11024, 0x10A9C, far(rest[OUT + 17]))                      # it cannot attack in the turn it comes
    calls(0x57CE8, rest[OUT + 18], 3)                                # may it attack directly?
    call(0x58FBA, 0x10A9C, far(rest[OUT + 19]))                      # a Toon attacks: the target must be one
    call(0x20E10, 0x119CC, far(rest[OUT + 20]))                      # Toon World leaves the field: is there another one?
    def instead(at, words, to, keeps=True):
        assert rom[at:at + 4] == struct.pack("<HH", *words), hex(at)
        rom[at:at + 4] = bl(at, (far_keeping if keeps else far)(to))
    comic = u16(added_cards.NEW_NUMBERS + 2 * new["Comic Hand"])
    assert comic == 0x762 and u32(0x20CB0) == 0x1CD and u32(0x49D20) == 0x403 and u32(0x49F40) == u32(0x49FE8) == u32(0x2088C) == u32(0x1B3A8) == u32(0x1B408) == u32(0x3ED5C) == 0x42C, "stubs.s"
    instead(0x20C84, (0x8804, 0x480A), rest[OUT + 21])               # Toon Kingdom leaves as Toon World does
    for a in (0x1B370, 0x1B3D2, 0x3ECAC): instead(a, (0x8800, 0x4288), rest[OUT + 22])        # Comic Hand takes control as Snatch Steal does
    instead(0x2086A, (0x8802, 0x4807), rest[OUT + 23], False)       # r12 is in use there, r3 is always 1
    assert u32(0x20B98) == 0x447; instead(0x20B80, (0x8801, 0x4805), rest[OUT + 26])
    instead(0x49CFA, (0x8801, 0x4808), rest[OUT + 24])
    for a, w in ((0x49F1C, 0x4808), (0x49FBE, 0x4809)): instead(a, (0x8801, w), rest[OUT + 25])
    calls(0x57108, may_act, 1)
    calls(0x385A8, destroy_card, 31)
    calls(0x249E8, battle, 4)
    call(0x22098, 0x53724, far(won_battle))
    call(0x16978, 0x70778, far(rest[OUT + 41])); call(0x169A2, 0x70B48, far(rest[OUT + 40]))                      # the element of an attack: hack/elements.c
    call(0x58CF8, 0x6164C, far(rest[15]))                           # Radiant Aegis Knight: the player's cursor for a target,
    call(0x66766, 0x6640C, far(rest[16]))                           # and whom each of the computer's monsters would attack
    # the other added cards
    call(0x20B14, 0x264D0, far(rest[17])); call(0x2176C, 0x264D0, far(rest[17]))       # a card of the field goes to the Graveyard, or is Tributed
    call(0x21E02, 0x264D0, far(rest[24]))                           # or it lost a battle
    call(0x28BD4, 0x948E4, far(rest[18]))                           # the call of an effect: whose it is
    call(0x50812, 0x64864, far(rest[19]))                           # the summon of all 16 Ritual Spell Cards
    for a in (0x35524, 0x6B9D2, 0x6D23E): call(a, 0x3539C, far(rest[21]))              # may a card of the hand be activated?
    # the Gods, hack/gods.c: the menu's Summon and Set; "can it be summoned?" for menu and computer; their Type, Attribute and its icon in the card view
    ours = far(rest[29]); call(0x25B34, 0x53CE8, ours); call(0x25B42, 0x53CE8, ours)
    calls(0x62ADC, rest[30], 15)
    assert u16(0xF25C) == 0x4028 and u16(0xF25E) == 0x0D03
    rom[0xF25C:0xF260] = bl(0xF25C, far(rest[31]))
    pointer(0x230BF4, 0, 0x89769E8); pointer(0x230C20, 0, 0x8976E08)      # the game has the picture and shows it nowhere
    icon = rom[0x976E88:0x976F50]                                   # the same for the line below the duel field: LIGHT's, with that picture and its colours
    assert icon[8:40] == rom[0x9768E8:0x976908]
    icon[8:40], icon[48:176] = rom[0x9769E8:0x976A08], rom[0x976E08:0x976E88]
    assert not bytes(rom[ICON - 256:ICON + 200]).strip(b"\0\xff"); rom[ICON:ICON + 200] = icon
    rom[ICON - 256:ICON - 56] = icon[:48] + bytes(128) + icon[176:]      # an empty one of the same form
    pointer(0x230C4C, 0x8977338, 0x8000000 + ICON)
    empty = 0x8000000 + ICON - 256
    assert u16(0x326EC) == 0x4029 and u16(0x326EE) == 0x0C89
    rom[0x326EC:0x326F0] = bl(0x326EC, far_keeping(rest[32]))               # and none of a Type: there is none for Divine-Beast
    assert u16(0x75612) == 0x4033 and u16(0x75614) == 0x0C9B
    rom[0x75612:0x75616] = bl(0x75612, far_keeping(rest[33])); pointer(0x230CC8, 0, empty)
    for a in (0x5F438, 0x4FB7C, 0x27EEC, 0x27F2A): call(a, 0x948E4, far(rest[36]))    # a card chooses its target
    # ---- lifetime counters, hack/progress.c ----
    assert bytes(rom[0x264D0:0x264DC]) == struct.pack("<6H", 0xB5F0, 0x0400, 0x0C04, 0x0409, 0x0C0D, 0x0412), "order"
    rom[0x264D0:0x264DC] = struct.pack("<HHII", 0x4778, 0x46C0, 0xE51FF004, rest[37])      # bx pc; nop; ldr pc, [pc, #-4]
    call(0x477AE, 0x47158, far(rest[41]))                           # the themed cards, hack/themed.c: what a Fusion takes, when it is carried out
    call(0x36480, 0x47158, far(rest[40])); call(0x5179A, 0x47158, far(rest[40]))        # and when it is asked if there is one
    call(0x47C7C, 0x46B98, far(rest[42]))                           # may this one stand for another?
    there = far(rest[43])
    call(0x27B22, 0x67350, far(rest[44]))                           # the computer answers an activation: Temporal Reversal
    calls(0x668F4, rest[45], 5)                                     # how a Battle Phase would end, in its head: hack/ai.c
    for a in SPECIALS: call(a, 0x10D64, there)      # "cannot be Special Summoned", where it is not asked in one breath with "can it be Summoned?"
    calls(0x642F8, rest[38], 11, far_keeping)                       # Normal Summon and Set: with Tributes?
    # Dark Magician of Chaos, hack/magician.c: where a card leaves the field
    for a, k in ((0x20A1A, 0), (0x2171E, 1), (0x21990, 2), (0x21D66, 3)): call(a, 0x11BFC, far(rest[OUT + k]))
    for a in (0x22210, 0x22360): call(a, 0x264D0, far(rest[OUT + 4]))
    rom_text = lambda n: text(0x89C47C + u32(0x953AC0 + 4 * n))
    call(0x4F1C6, 0x66E9C, far(rest[OUT + 6]))                      # may the computer answer an attack with this card?
    about = [n for n in range(1, max(new.values()) + 1) if u32(added_cards.NEW + 4 * n) >> 20 & 31 > 20 and '"Dark Magician"' in rom_text(n)]
    assert about == [262, 324, 1161, 1164], ("magician.c: names_him", about)
    call(0x47F2C, 0x64864, far(rest[39]))                           # the summon of Polymerization, which Fusion Gate uses too
    call(0x7862A, 0x78338, far_keeping(rest[34]))                   # trunk and deck
    assert u16(0x78636) == 0x4001 and u16(0x78638) == 0x0D09
    rom[0x78636:0x7863A] = bl(0x78636, far_keeping(rest[35]))
    for a, op in ((0xEACE, 0x2C06), (0xFC06, 0x2806)): assert u16(a) == op; struct.pack_into("<H", rom, a, op + 1)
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
        room_for(8); load, there = u16(a), stubs[0]
        assert load >> 11 == 9 and u32((a + 4 & ~3) + 4 * (load & 255)) == 0x896A7F0, hex(a)
        far(to); struct.pack_into("<HH", rom, there, 0x4800, 0x4700)    # by r0: r3 may be in use
        rom[a:a + 4] = bl(a, there)
    # ---- pictures on the small cards, hack/pictures.c ----
    PALETTE_AT, last = added_cards.NEW_PALETTES, max(new.values())
    make_gba.PALETTES, make_gba.PICTURES = PALETTE_AT, added_cards.NEW_PICTURES
    thumbs = b"".join(make_gba.thumb(rom, n) for n in range(1, last + 1))
    thumbs += b"".join(with_counters(thumbs[(new["Skilled Dark Magician"] - 1) * len(thumbs) // last:][:len(thumbs) // last], n) for n in (1, 2, 3))
    thumbs += with_counters(thumbs[(new["Breaker the Magical Warrior"] - 1) * 236:][:236], 1)
    assert last == 1240 and not bytes(rom[THUMBS:THUMBS + len(thumbs)]).strip(b"\0\xff"), "pictures.c: CARDS, THUMBS"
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
    assert len(set(ids)) == len(ids) and not set(ids) & {u32(EFFECTS + 24 * i) for i in range(COUNT)}
    plain = {u16(added_cards.NEW_NUMBERS + 2 * new[c]) for c in [*(c for c in OTHERS if "effect" not in OTHERS[c]), *("Elemental HERO " + c for c in ("Avian", "Burstinatrix", "Clayman", "Sparkman")), "Luster Dragon", "Luster Dragon #2"]}
    spells = {u16(added_cards.NEW_NUMBERS + 2 * new[c]) for c in OTHERS if "attribute" not in OTHERS[c]} | {u16(added_cards.NEW_NUMBERS + 2 * new[c]) for c in ("Power Bond", "Temporal Reversal", "Dedication through Light and Darkness", "Magician's Circle", "Skilled Dark Magician", "Dragon Spirit of White", "Ancient Rules", "Kaibaman", "Black Metal Dragon", "Red-Eyes Spirit", "Inferno Fire Blast", "Toon Dark Magician", "Toon Table of Contents", "Comic Hand", "Icarus Attack", "Harpie Channeler", "Hysteric Sign", "Harpie Dancer", "Harpie's Feather Storm", "Harpie's Feather Rest", "Reactor Slime", "Ancient Chant", "Soul Crossing", "Dark Spirit's Mastery", "Sentence of Doom", "The Flute of Summoning Dragon", "E - Emergency Call", "Fusion Recovery", "Miracle Fusion", "Reinforcement of the Army", "Skyscraper", "R - Righteous Justice", "Hero Signal",
                                                                            "Elemental HERO Thunder Giant", "Elemental HERO Wild Wingman", "Elemental HERO Rampart Blaster", "Elemental HERO Tempest")}
    costs = {u16(added_cards.NEW_NUMBERS + 2 * new[c]) for c in ("Dedication through Light and Darkness", "Skilled Dark Magician", "Kaibaman")}
    ids = [u16(added_cards.NEW_NUMBERS + 2 * number[c]) for c in ("Bone Mouse", "Clown Zombie")] + [i for i in ids if i not in plain]
    metal = u16(added_cards.NEW_NUMBERS + 2 * new["Black Metal Dragon"])
    # a monster is activated in the hand: Thunder Dragon, Cocoon of Evolution, and whatever else the menu offers it for goes the way of the Cocoon, without its price
    assert u16(0x25BC2) == 0xE2DD; struct.pack_into("<H", rom, 0x25BC2, 0xE000 | (0x25BEC - 0x25BC2 - 4) >> 1)
    # or that of Thunder Dragon, which is discarded: hand_way in hack/mai.c says so with 0
    assert rom[0x25BBA:0x25BC2] == struct.pack("<4H", 0x20D4, 0x0040, 0x4281, 0xD01C)
    rom[0x25BBA:0x25BC0] = bl(0x25BBA, far(rest[OUT + 11])) + struct.pack("<H", 0x2800)
    kingdom = u16(added_cards.NEW_NUMBERS + 2 * new["Toon Kingdom"])
    assert kingdom == 0x71A and added_cards.NEW_NUMBERS == 0xC01400, "wwe.c: TOON_KINGDOM_ID, card_id"
    entries = [struct.unpack_from("<6I", rom, EFFECTS + 24 * i) for i in range(COUNT)]
    entries += [(i, resolve, rest[OUT + 7] if i == metal else 0, rest[22] if i in spells else 0, rest[OUT + 5] if i in costs else 0, rest[OUT + 8] if i == metal else 0) for i in ids]
    snatch = entries[[e[0] for e in entries].index(0x42C)]
    assert snatch == (0x42C, 0x803EC55, 0x80343F5, 0, 0, 0x8049C9D)
    entries = [(comic, resolve, snatch[2], rest[22], 0, snatch[5]) if e[0] == comic else e for e in entries]      # Comic Hand chooses its monster as Snatch Steal does
    dust = [e[0] for e in entries].index(0x446); assert entries[dust] == (0x446, 0x803F4D9, 0x8034621, 0, 0, 0x804B7E5)
    entries[dust] = (0x446, rest[OUT + 38], 0x8034621, 0, 0, rest[OUT + 39])           # Dust Tornado, for the computer too: hack/mai.c
    kycoo = [e[0] for e in entries].index(0x5E7); assert entries[kycoo] == (0x5E7, 0x80454CD, 0, 0, 0, 0)
    entries[kycoo] = (0x5E7, rest[OUT + 42], 0, 0, 0, 0)             # the computer chooses for itself: hack/nameless.c
    noble = [e[0] for e in entries].index(0x486); assert entries[noble] == (0x486, 0x8040DBD, 0x80346DD, 0, 0, 0x804BAD1)
    entries[noble] = (*entries[noble][:5], rest[OUT + 44])
    entries.sort()
    assert len({e[0] for e in entries}) == COUNT + len(ids)
    table = b"".join(struct.pack("<6I", *e) for e in entries)
    free = free + 3 & ~3
    assert not bytes(rom[free:free + len(table)]).strip(b"\0\xff")
    rom[free:free + len(table)] = table
    pointer(free + 24 * [e[0] for e in entries].index(0x13C) + 8, 0x8033949, rest[OUT + 9])        # Cyber Shield's targets: the new Harpie Ladies too, hack/joey.c
    at = free + 24 * [e[0] for e in entries].index(0x1A3) + 12      # Cyber-Stein's condition
    assert u32(at - 12) == 0x1A3
    pointer(at, 0x8035C39, stein)
    where, by = added_cards.literals(rom)
    assert len(where[0x8000000 + EFFECTS]) == 11
    for p in where[0x8000000 + EFFECTS]: pointer(p, 0x8000000 + EFFECTS, 0x8000000 + free)
    free += len(table)
    assert u16(0x53B60) == 0x24D4 and u16(0x53B62) == 0x0064        # movs r4, #212; lsls r4, #1: the last place
    last_place = (COUNT + len(ids) - 1 + 3) // 4                    # now in fours: 255 pairs are too few; what the search finds behind the cards has an ID higher than all
    assert last_place < 256 and len(table) == 24 * (COUNT + len(ids))
    rom[0x53B60:0x53B64] = struct.pack("<2H", 0x2400 | last_place, 0x00A4)
    for _ in range(4 * last_place + 1 - COUNT - len(ids)): rom[free:free + 24] = struct.pack("<6I", 0xFFFF, 0, 0, 0, 0, 0); free += 24
    free += 4                                                       # stays 0
    # The Spells the computer tries one after the other when it cannot win the battle as things stand: Toon Kingdom before the other Field Spells.
    TRIED, TRY = 0x175194, 53
    assert u16(TRIED + 10) == 0x149 and len(where[0x8000000 + TRIED]) == 1 and u16(0x6C3FC) == 0x2800 | TRY - 1
    tried = free + 3 & ~3
    rom[tried:tried + 2 * TRY + 2] = rom[TRIED:TRIED + 10] + struct.pack("<H", kingdom) + rom[TRIED + 10:TRIED + 2 * TRY]
    pointer(by[0x6C3DC], 0x8000000 + TRIED, 0x8000000 + tried)
    rom[0x6C3FC:0x6C3FE] = struct.pack("<H", 0x2800 | TRY)
    free = tried + 2 * TRY + 2
    # The same for the equips it puts on its own monsters: these the game's list forgot, though several of its duelists play them. try_equip in converge.c has the last word.
    EQUIPS, WORN, FORGOTTEN = 0x1751FE, 35, ("Snatch Steal", "United We Stand", "Mage Power", "Lightning Blade", "Megamorph")
    assert u16(EQUIPS) == 0x12C and len(where[0x8000000 + EQUIPS]) == 1 and u16(0x6C434) == 0x2800 | WORN - 1
    worn = struct.pack("<5H", *(u16(added_cards.NEW_NUMBERS + 2 * number[c]) for c in FORGOTTEN)); tried = free + 3 & ~3
    rom[tried:tried + 2 * WORN + len(worn)] = worn + rom[EQUIPS:EQUIPS + 2 * WORN]
    pointer(*where[0x8000000 + EQUIPS], 0x8000000 + EQUIPS, 0x8000000 + tried)
    rom[0x6C434:0x6C436] = struct.pack("<H", 0x2800 | WORN + len(FORGOTTEN) - 1)
    free = tried + 2 * WORN + len(worn)
    # Supreme General attacks twice like Hayabusa Knight: the two places that ask for the knight get a list of IDs in which he is one.
    twice = free + 3 & ~3
    size = 2 * (max(new.values()) + 1)
    rom[twice:twice + size] = rom[added_cards.NEW_NUMBERS:added_cards.NEW_NUMBERS + size]
    struct.pack_into("<H", rom, twice + 2 * new["Supreme General, World Conqueror"], 0x538)
    struct.pack_into("<H", rom, twice + 2 * new["Cyber Twin Dragon"], 0x538)
    struct.pack_into("<H", rom, twice + 2 * new["Spear Dragon"], 0x540)          # after his attack into Defense Position, like Goblin Attack Force
    for a in (0x582EE, 0x59BAC, 0x5BA3A, 0x1D29E): pointer(by[a], 0x8000000 + added_cards.NEW_NUMBERS, 0x8000000 + twice)
    # Cyber End Dragon and Ancient Gear Golem: damage through Defense Position, like Mad Sword Beast, by one more such list.
    pierce = twice + size + 3 & ~3
    rom[pierce:pierce + size] = rom[added_cards.NEW_NUMBERS:added_cards.NEW_NUMBERS + size]
    for c in ("Cyber End Dragon", "Ancient Gear Golem", "Spear Dragon", "Elemental HERO Bladedge"): struct.pack_into("<H", rom, pierce + 2 * new[c], 0x53D)
    assert by[0x24D20] == 0x24D60 and pierce + size <= FRAME
    pointer(0x24D60, 0x8000000 + added_cards.NEW_NUMBERS, 0x8000000 + pierce)
    # ---- animations of the key cards ----
    effect_table = u32(min(where[0x8000000 + EFFECTS])) - 0x8000000
    rom = animations.lay(rom, effect_table, COUNT + len(ids), {**number, **new}, lambda n: u16(added_cards.NEW_NUMBERS + 2 * n), *rest[12:15])
    elements.lay(rom)                                               # the blows of the six attributes
    def picture(old, new):                                          # the deck boxes: behind the animations
        assert len(where[old]) == 1, hex(old)
        for p in where[old]: pointer(p, old, new)
    boxes.lay(rom, BOXES, [d["box"] for d in starters], picture)
    # ---- the opening: the thanks instead of the makers' logos, and our title ----
    b = opening.data()
    if bytes(rom[opening.AT:opening.AT + len(b)]).strip(b"\0\xff"): sys.exit("The space for the opening is not free.")
    rom[opening.AT:opening.AT + len(b)] = b
    thanks, *title = struct.unpack_from("<5I", code, OPENING)
    pointer(0x2284E0, 0x80002F1, thanks)                           # after the start's own preparation; the other two logos never come: the tribute goes on to the title
    for i, (old, new_) in enumerate(zip((0x8000A8D, 0x8000AE5, 0x8000BC1, 0x8000B91), title)): pointer(0x2285F4 + 4 * i, old, new_)
    return bytes(rom)


SPECIALS = (0x32950, 0x378D0, 0x38030, 0x3FBC2, 0x41406, 0x4266E, 0x4295E, 0x4483A, 0x50C62, 0x51BB2, 0x5293E, 0x64782, 0x65492, 0x655CA, 0x6C002, 0x6C0F8, 0x6CB6C)
BOXES = 0x13F8000                                                   # the pictures of the three deck boxes; to 0x1400000, where the card pictures begin
SOURCE = {c["name"]: c for c in tomllib.load(open(os.path.join(HERE, "../cards/cards.toml"), "rb"))["card"]}
OTHERS = {c: SOURCE[c] for c in tomllib.load(open(os.path.join(HERE, "convergence.toml"), "rb"))["others"]}


def with_counters(thumb, n):                                        # a small picture with n orbs at its lower edge; for them the two colours that are used least
    colour, count, pixel = list(struct.unpack("<11H", thumb[:22])), list(thumb[22:33]), [b >> s & 15 for b in thumb[36:] for s in (0, 4)]
    a, b = sorted(range(11), key=lambda i: count[i])[:2]
    near = lambda c: min((i for i in range(11) if i not in (a, b)), key=lambda i: sum((colour[i] >> s & 31) - (colour[c] >> s & 31) and ((colour[i] >> s & 31) - (colour[c] >> s & 31)) ** 2 for s in (0, 5, 10)))
    to = {a: near(a), b: near(b)}; pixel = [to.get(p, p) for p in pixel]
    colour[a], colour[b] = 31 | 30 << 5 | 6 << 10, 2 | 2 << 5 | 4 << 10; count[a] = count[b] = 60
    for k in range(n):
        for y in range(5):
            for x in range(5):
                if (x, y) in ((0, 0), (4, 0), (0, 4), (4, 4)): continue
                pixel[16 * (19 + y) + 5 * k + x] = a if 0 < x < 4 and 0 < y < 4 else b
    return struct.pack("<11H11B3x", *colour, *count) + bytes(pixel[i] | pixel[i + 1] << 4 for i in range(0, 400, 2))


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


FONT = 0x359600                                                     # hack/screen.c
def width(rom, line):
    """How many pixels `text` in hack/screen.c needs."""
    sign, place = ",.:;?!-/'()+=<>%&#*", (0x9D, 0x9C, 0x9A, 0x99, 0x98, 0x97, 0x83, 0x82, 0x7A, 0x77, 0x76, 0x65, 0x5F, 0x5D, 0x5C, 0x4D, 0x4B, 0x4C, 0x4A)
    n = 0
    for c in line:
        g = ord(c) if c >= "a" else ord(c) - 1 if c.isalnum() else -place[sign.index(c)] if c in sign else 32
        any_ = 0
        for x in rom[FONT + 8 * g:FONT + 8 * g + 8]: any_ |= x
        n += 4 if c == " " or not any_ else any_.bit_length() - (any_ & -any_).bit_length() + 2
    return n


def quest_data(rom, config, duelists, card, ids, string, put, speech, first, limit, number, new, music):
    """quests.toml as the end of `City` and `Quest`, `Stage` in hack/economy.h; first: the number of the first dialogue. -> bytes, dialogues"""
    said, out = [], b""
    places = tomllib.load(open(os.path.join(HERE, "economy.toml"), "rb"))["map"]["places"]
    played = opponents.known(config["boss"])
    def say(actor, words): said.append(speech(actor, words)); return first + len(said) - 1
    quests = tomllib.load(open(os.path.join(HERE, "quests.toml"), "rb"))["quest"]
    if len(quests) > 3: sys.exit("quests.toml: three quests at most.")
    for q in quests:
        stages = b""
        if not 1 <= len(q["stage"]) <= 6 or "deck" not in q["stage"][-1]: sys.exit(f"{q['name']}: 1 to 6 stages, the last one a duel.")
        for s in q["stage"]:
            deck = s.get("deck", {})
            for c, n in deck.items():
                if n > (limit(card(c)) if number[c] <= CARDS else 3): sys.exit(f"{q['name']}: {n} x {c}; the game would throw out all of them.")
                word = struct.unpack_from("<I", rom, added_cards.NEW + 4 * number[c])[0]
                if (word >> 20 & 31 > 20 or word >> 18 & 3 == 1) and c not in played: sys.exit(f"{q['name']}: was never seen in the computer's hands: {c}")
            if deck and not 40 <= sum(deck.values()) <= 60: sys.exit(f"{q['name']}: {sum(deck.values())} cards; 40 to 60 are needed.")
            if len(s["goal"]) != 2: sys.exit(f"{q['name']}: two lines for {s['goal']}")
            for line in s["goal"]:
                if width(rom, line) > 220: sys.exit(f"{q['name']}: too wide for the page: {line}")
            k = duelists.index(s["opponent"]) if deck else 0
            stages += struct.pack("<4B4H4I", places.index(s["place"]), k, music(k) if deck else 0, 0, say(s["speaker"], s["say"]), say(s["speaker"], s["won"]) if deck else 0,
                                  say(s["speaker"], s["lost"]) if deck else 0, 0, string(s["who"]), *map(string, s["goal"]), ids([card(c) for c, n in deck.items() for _ in range(n)]) if deck else 0)
        if new.get(q["card"]) not in (1145, 1146, 1158): sys.exit(f"{q['name']}: the reward must be a God.")
        sources.note("quest", len(out) // 20, [card(q["card"])])
        out += struct.pack("<2I4H4B", string(q["name"]), put(stages), q["wins"], card(q["card"]), say(q["speaker"], q["opens"]), say(q["speaker"], q["ever"]), len(q["stage"]), 0, 0, 0)
    return struct.pack("<2I", put(out), len(quests)) + progress_data(rom, string, put, card, ids, number, new), said


PHARAOH_LOOK = 0x6B                                                 # the picture of our other packs
def duel_data(rom, config, duelists, card, ids, string, put, speech, first, limit, number, new, music):
    """themed.toml as the end of `City` and `ThemedDuel` in hack/economy.h. -> bytes, dialogues"""
    t = tomllib.load(open(os.path.join(HERE, "themed.toml"), "rb")); said = []
    themed = tomllib.load(open(os.path.join(HERE, "convergence.toml"), "rb"))["themed"]
    played = opponents.known(config["boss"]) | set(themed)
    word = lambda c: struct.unpack_from("<I", rom, added_cards.NEW + 4 * number[c])[0]
    def say(actor, words, place=10): said.append(speech(actor, words, place)); return first + len(said) - 1
    opens = say(t["speaker"], t["opens"])
    if len(t["duel"]) > 9 or [q["wins"] for q in t["duel"]] != sorted(q["wins"] for q in t["duel"]): sys.exit("themed.toml: nine duels at most, in the order in which they open.")
    def duel(q, reward, style="themed"):
        deck = q["deck"]; main = sum(n for c, n in deck.items() if word(c) >> 18 & 3 != 2 or word(c) >> 20 & 31 > 20)
        if not 40 <= main <= 60: sys.exit(f"{q['name']}: {main} cards; 40 to 60 are needed.")
        for c, n in deck.items():
            if n > (limit(card(c)) if number[c] <= CARDS and style != "rival" else 3): sys.exit(f"{q['name']}: {n} x {c}; the game would throw out all of them.")
            if (word(c) >> 20 & 31 > 20 or word(c) >> 18 & 3 == 1) and c not in played: sys.exit(f"{q['name']}: was never seen in the computer's hands: {c}")
        if reward and (not 1 <= len(q["reward"]) <= (8 if style == "master" else 5) or style == "themed" and not set(q["reward"]) <= set(themed) & set(deck)): sys.exit(f"{q['name']}: the reward: one to five, themed cards of its own deck.")
        for line, wide in ((q["name"], 100 if reward and style == "themed" else 140), (q["text"], 220), (q.get("prize", ""), 185)):
            if width(rom, line) > wide: sys.exit(f"{q['name']}: too wide for the page: {line}")
        k = duelists.index(q["opponent"])
        return struct.pack("<5I3H6B", string(q["name"]), string(q["text"]), string(q.get("prize", "")), ids([way(style, q["name"], "balanced")] + [card(c) for c, n in deck.items() for _ in range(n)]), ids([card(c) for c in q["reward"]]) if reward else 0,
                           *(say(q.get("speaker", q["opponent"]), q[w], q.get("place", 10)) for w in ("say", "won", "lost")), k, music(k), q.get("wins", 0), 0, 0, 0)
    duels = b"".join(duel(q, True) for q in t["duel"])
    for i, q in enumerate(t["duel"]): sources.note("themed", i, [card(c) for c in q["reward"]])
    p = tomllib.load(open(os.path.join(HERE, "pharaoh.toml"), "rb")); played |= set(tomllib.load(open(os.path.join(HERE, "convergence.toml"), "rb"))["gods"]) | {"The Winged Dragon of Ra"}
    if len(p["trial"]) != 4 or len(p["cards"]) != 5: sys.exit("pharaoh.toml: four trials and five cards")
    words = [say(p["speaker"], p[w]) for w in ("opens", "draw", "interrupted", "ending")]
    places = tomllib.load(open(os.path.join(HERE, "economy.toml"), "rb"))["map"]["places"]
    pharaoh = struct.pack("<2I4H4B", put(b"".join(duel(q, False) for q in p["trial"])), ids([card(c) for c in p["cards"]]), *words, places.index(p["place"]), PHARAOH_LOOK, 0, 0)
    masters = tomllib.load(open(os.path.join(HERE, "masters.toml"), "rb"))["master"]; out = b""; played |= set(tomllib.load(open(os.path.join(HERE, "convergence.toml"), "rb"))["magician"]) | set(tomllib.load(open(os.path.join(HERE, "convergence.toml"), "rb"))["kaiba"]) | set(tomllib.load(open(os.path.join(HERE, "convergence.toml"), "rb"))["joey"]) | set(tomllib.load(open(os.path.join(HERE, "convergence.toml"), "rb"))["mai"]) | set(tomllib.load(open(os.path.join(HERE, "convergence.toml"), "rb"))["pegasus"]) | set(tomllib.load(open(os.path.join(HERE, "convergence.toml"), "rb"))["marik"]) | set(tomllib.load(open(os.path.join(HERE, "convergence.toml"), "rb"))["bakura"]) | {"Destiny Board", "Spirit Message \"I\"", "Spirit Message \"N\"", "Spirit Message \"A\"", "Spirit Message \"L\"", "Headless Knight", "Mask of Darkness"} | {"Thousand Knives"}      # hack/magician.c, kaiba.c, joey.c, mai.c, toons.c, marik.c and bakura.c play them
    called = lambda n: bytes(rom[added_cards.ENGLISH + 64 * n:added_cards.ENGLISH + 64 * n + 64]).split(b"\0")[0].decode("latin1").strip()
    if len(masters) > 8: sys.exit("masters.toml: eight at most.")
    for i, q in enumerate(masters):
        if not 1 <= q["need"] <= 250 or width(rom, q.get("label", q["card"])) > 125: sys.exit(f"{q['name']}: need: 1 to 250")
        copies = [n for n in range(1, max(new.values()) + 1) if called(n) == q["card"]]
        out += duel(q, True, "master") + struct.pack("<3IH2B", put(duel({**q["semi"], "name": q["name"]}, False)) if "semi" in q else 0, string(q.get("label", q["card"])), ids(copies + [0] + [n for n in range(1, max(new.values()) + 1) if called(n) in q.get("also", [])]), say(q["opponent"], q["opens"]), q["need"], q.get("in_deck", 0) | 2 * q.get("takes", 0) | 4 * q.get("once", 0) | 8 * q.get("any", 0) | 16 * q.get("rises", 0) | 32 * q.get("shadow", 0))
        sources.note("master", i, [card(c) for c in q["reward"]])
    v = tomllib.load(open(os.path.join(HERE, "rival.toml"), "rb")); played |= set(v["tested"]) | set(v["pool"]); who = b""; pool = [card(c) for c in v["pool"]]
    for q in v["stage"]:                                            # the deck of a stage is never played: hack/rival.c draws one of those behind
        if q["dp"] % 50: sys.exit(f"{q['name']}: DP in steps of 50.")
        who += duel({**q, "deck": v["deck"][0]["cards"], "opponent": v["music"], "speaker": q["portrait"], "text": "", "wins": q["dp"] // 50}, False, "rival")
    for q in v["deck"]:
        if sum(n for c, n in q["cards"].items() if word(c) >> 18 & 3 != 2 or word(c) >> 20 & 31 > 20) != 40: sys.exit(f"{q['name']}: 40 cards.")
        who += duel({**v["stage"][0], "name": q["name"], "deck": q["cards"], "opponent": v["music"], "speaker": v["stage"][0]["portrait"], "text": ""}, False, "rival")
    sources.note("rival", 0, pool)
    g = tomllib.load(open(os.path.join(HERE, "vagabonds.toml"), "rb")); played |= set(g["tested"]); strangers = b""; there = [q for q in g["vagabond"] if "cards" in q]
    if len(there) != 8 or "opens" not in there[7]: sys.exit("vagabonds.toml: six, the leader and Jaden.")
    for q in there:
        if width(rom, q["name"]) > 80: sys.exit(f"{q['name']}: too long for the map.")
        strangers += duel({**q, "deck": q["cards"], "opponent": g["music"], "speaker": q["portrait"], "text": ""}, False, "rival" if q is there[6] else "themed") + struct.pack("<I2H2I", put(portraits.face(q["portrait"])), say(q["portrait"], q["again"], q["place"]), q.get("look", 0), ids(sorted({card(c) for c in q["cards"]})) if "opens" in q else 0, say(q["portrait"], q["opens"], q["place"]) if "opens" in q else 0)
    for i, q in enumerate(there): sources.note("vagabond", i, [card(c) for c in q["cards"]])
    strangers = struct.pack("<I4H", put(strangers), len(there), g["first"], g["again"], 0)
    return (struct.pack("<I2BH", put(duels), len(t["duel"]), 0, opens) + struct.pack("<I", put(pharaoh)), struct.pack("<2I", put(out), len(masters)),
            struct.pack("<I2BH2I", put(who), len(v["stage"]), v["every"], v["again"], ids(pool), len(v["deck"])) + strangers, said)


def progress_data(rom, string, put, card, ids, number, new):
    """progress.toml as `Progression` in hack/progress.h"""
    t = tomllib.load(open(os.path.join(HERE, "progress.toml"), "rb"))
    counts = ["spells", "traps", "summons", "tributes", "fusions", "attacks", "duels"]
    TYPES, ATTRIBUTES = added_cards.TYPES[:20], {k: v for k, v in added_cards.ATTRIBUTES.items() if v < 7}
    stat = lambda n: struct.unpack_from("<I", rom, added_cards.NEW + 4 * n)[0]
    kind, monster = lambda n: stat(n) >> 20 & 31, lambda n: 1 <= stat(n) >> 20 & 31 <= 20
    last, rare = max(new.values()), {n: k for n, k in in_packs(rom).items() if 0 < n <= CARDS}
    pool = sorted(set(rare) | {n for n in new.values() if n <= 1144})           # what can be won: in the game's packs, or ours; without the Gods
    bitmap = lambda l: put(bytes(sum(1 << n % 8 for n in l if n // 8 == k) for k in range(last // 8 + 1)))
    def fits(line, wide, what=""):
        if width(rom, line) > wide: sys.exit(f"progress.toml: too wide{what}: {line}")
        return string(line)
    # exclusive packs
    packs, out = {}, b""
    def pack(name, l):
        nonlocal out
        if len(l) < 10 or 0 in l: sys.exit(f"{name}: too few cards.")
        sources.note("exclusive", len(packs), l); packs[name] = len(packs) + 1; out += struct.pack("<2I4B", fits(name, 130), ids(l), 0x6B, 0, 0, 0)
    for p in t["pack"]:
        kinds = [{"Trap": 21, "Spell": 22}[k] for k in p.get("kinds", [])]
        pack(p["name"], [n for n in sorted(rare) if rare[n] <= p["rare"] and (not kinds or kind(n) in kinds)])
    of = {}
    for a, v in ATTRIBUTES.items(): of[a] = [n for n in pool if monster(n) and stat(n) >> 29 == v]; pack(t["attributes"]["packs"][a], of[a])
    for i, k in enumerate(TYPES):
        of[k] = [n for n in pool if kind(n) == i + 1]
        if len(of[k]) >= 10: pack(t["types"]["packs"].get(k, f"{k} Legacy"), of[k])
    # tracks
    tracks = b""; count = 0
    def track(name, steps, how, what=0, cards=0):
        nonlocal tracks, count
        if any(a[0] >= b[0] for a, b in zip(steps, steps[1:])) or len(steps) > 40 or steps[0][0] < 1: sys.exit(f"{name}: the steps must rise, 40 at most.")
        tracks += struct.pack("<3I4B", fits(name, 108), put(b"".join(struct.pack("<3H", s[0], s[1], s[2] if len(s) > 2 else 0) for s in steps)), cards, len(steps), how, what, 0); count += 1
    given = lambda q: [[*s[:2], packs[q["pack"]]] if len(s) > 2 else s for s in q["steps"]]
    for l in t["ladder"]:
        if l["count"] not in counts: sys.exit(f"{l['name']}: nothing like that is counted: {l['count']}")
        track(l["name"], l["steps"], 0, counts.index(l["count"]))
    if count > 7: sys.exit("progress.toml: the page has room for 7 ladders.")
    track("Duelist Level", given(t["level"]), 1)
    if len(pool) < t["unique"]["steps"][-1][0]: sys.exit(f"Only {len(pool)} different cards can be won.")
    track(t["unique"]["name"], given(t["unique"]), 2)
    already = {c.get("type", c.get("attribute")) for c in tomllib.load(open(os.path.join(HERE, "city.toml"), "rb"))["collection"]}
    quarters = lambda name, dp, p: [[-(-len(of[name]) * q // 4), 0 if q == 4 and name in already else dp[q - 1], p if q == 2 else 0] for q in (1, 2, 3, 4)]
    for a, v in ATTRIBUTES.items(): track(f"{a} monsters", quarters(a, t["attributes"]["dp"], packs[t["attributes"]["packs"][a]]), 3, v)
    for i, k in enumerate(TYPES): track(k, quarters(k, t["types"]["large" if len(of[k]) >= 40 else "dp"], packs.get(t["types"]["packs"].get(k, f"{k} Legacy"), 0)), 4, i + 1)
    for q in t["set"]:
        l = [card(c) for c in q["cards"]]
        if not q.get("quests") and set(l) - set(pool): sys.exit(f"{q['name']}: cannot be won: {[c for c in q['cards'] if card(c) not in pool]}")
        track(q["name"], [[len(l), q["dp"], packs[q["pack"]]]], 5, 0, ids(l))
    if count > 64: sys.exit("64 tracks at most.")
    feats = b"".join(struct.pack("<2IH2B", fits(f["name"], 131), fits(f["text"], 220), f["dp"], 3 if f.get("hidden") else ["Bronze", "Silver", "Gold"].index(f["tier"]), packs[f["pack"]] if "pack" in f else 0) for f in t["feat"])
    if [f["name"] for f in t["feat"]][16:18] != ["One Tribe", "The Impossible Comeback"] or len(t["feat"]) != 38: sys.exit("feats: the order is that of hack/progress.c.")
    ways = ["level", None, "champion", "tournaments", "dragons", "bosses", "pharaoh", "unique", "attributes", "types", "master", "rival", "vagabond"]
    titles = b""
    for q in t["title"]:
        by = next(k for k in q if k in ways or k in counts)
        titles += struct.pack("<2IH2B", fits(q["name"], 140), fits(q["text"], 220), q[by], ways.index(by) if by in ways else 1, 0 if by in ways else counts.index(by))
    if len(t["title"]) > 32: sys.exit("32 titles at most.")
    x = t["xp"]
    PROGRESS.update(pool=pool, of=of, packs=packs, rare=rare)
    return struct.pack("<I", put(struct.pack("<6I6BH8H2H", put(tracks), put(feats), put(titles), put(out), bitmap(pool), bitmap([n for n in rare if rare[n] >= t["common"]]), count, len(t["ladder"]), len(t["feat"]), len(t["title"]),
                                           len(packs), x["strength"], t["duel"], *(x[k] for k in ("duel", "win", "strong", "challenge", "major", "tournament", "boss", "quest")), t["level"]["first"], t["level"]["more"])))
PROGRESS = {}                                                       # for the tests

def way(kind, which, default=None):
    """styles.toml: how the computer plays a deck, as the word in front of its cards"""
    BITS = {"standard": 0, "balanced": 1, "aggressive": 3, "defensive": 5, "control": 9, "tribute": 17, "fusion": 33}
    t = tomllib.load(open(os.path.join(HERE, "styles.toml"), "rb"))[kind]; words = t.get(str(which), default)
    if words is None or any(w not in BITS for w in words.split()): sys.exit(f"styles.toml: {kind}, {which}: {words}")
    bits = 0
    for w in words.split(): bits |= BITS[w]
    return 0x8000 | bits


def rule_of(q):
    """What a deck must keep to: a rule of hack/city.c, and the Type or Attribute it is about."""
    rule, plainly = q.get("rule", ""), {"": 0, "no Spells": 1, "no Traps": 2, "low Levels": 3, "no Fusion Deck": 4, "no card twice": 7, "one Attribute": 8, "one Type": 9, "weak monsters": 10, "common cards": 11}
    if rule in plainly: return plainly[rule], 0
    if rule in added_cards.TYPES: return 5, added_cards.TYPES.index(rule) + 1
    if rule in added_cards.ATTRIBUTES: return 6, added_cards.ATTRIBUTES[rule]
    sys.exit(f"{q.get('name', q.get('boss'))}: no such rule: {rule}")


def events_data(rom, city, config, duelists, card, ids, string, put, speech, first, new, music):
    """events.toml as `Events` in hack/events.h. -> bytes, dialogues"""
    t = tomllib.load(open(os.path.join(HERE, "events.toml"), "rb")); read = lambda f: tomllib.load(open(os.path.join(HERE, f), "rb"))
    lists = {d["list"]: d["duelist"] for d in read("opponents.toml")["deck"]}; themed = {d["name"]: d for d in read("themed.toml")["duel"]}
    packs, bosses = [p["name"] for p in city["pack"]], [b["name"] for b in config["boss"]]
    def fits(line, wide):
        if width(rom, line) > wide: sys.exit(f"events.toml: too wide: {line}")
        return string(line)
    weekly, once = [q for q in t["event"] if "weekly" in q], [q for q in t["event"] if "weekly" not in q]
    if [q["name"] for q in t["event"]] != [q["name"] for q in weekly + once] or {q["weekly"] for q in weekly} != {0, 1, 2, 3} or len(once) > 8 or [q["wins"] for q in once] != sorted(q["wins"] for q in once): sys.exit("events.toml: first the weekly ones, at least one for each of the four weeks; then 8 at most, in the order in which they open.")
    out = b""
    for i, q in enumerate(t["event"]):
        bouts = b""
        for d in q["duel"]:
            k = duelists.index(d["duelist"])
            if "list" in d and lists[d["list"]] != d["duelist"]: sys.exit(f"{q['name']}: list {d['list']} is {lists[d['list']]}'s.")
            deck = ids([way("themed", d["themed"])] + [card(c) for c, n in themed[d["themed"]]["deck"].items() for _ in range(n)]) if "themed" in d else 0
            bouts += struct.pack("<2B3HI", k, d.get("list", music(k)), d.get("you", 0), d.get("foe", 0), card(d["start"]) if "start" in d else 0, deck)
        prize = [card(c) for c in ([q["prize"]] if isinstance(q["prize"], str) else q["prize"])]
        if set(prize) & set(new.values()): sys.exit(f"{q['name']}: the prize must be a card of the game.")       # neither a God nor a Convergence Monster
        if not 1 <= len(q["duel"]) <= 3 or ("weekly" not in q and (len(prize) != 1 or "knockout" in q)): sys.exit(f"{q['name']}: one to three duels; one prize and no knockout for what comes only once.")
        r, what = rule_of(q); n = i if "weekly" in q else i - len(weekly)
        sources.note("event" if "weekly" in q else "once", n, prize)
        out += struct.pack("<4I2H8B", fits(q["name"], 120), fits(q["text"], 220), put(bouts), ids(prize), q["wins"], q["dp"], len(q["duel"]), q.get("weekly", -1) + 1, q.get("knockout", False), r, what,
                           packs.index(q["pack"]), bosses.index(q["field"]) + 1 if "field" in q else 0, 0 if "weekly" in q else n)
    if [q["boss"] for q in t["trial"]] != bosses: sys.exit("events.toml: one trial for each boss, in their order.")
    trials = b"".join(struct.pack("<I3H2B", fits(q["text"], 220), q.get("you", 0), q.get("foe", 0), q["dp"], *rule_of(q)) for q in t["trial"])
    COUNTS = ["spells", "traps", "summons", "tributes", "fusions", "attacks", "duels", "wins", "specials", "rituals", "flips", None, "strong", "tournaments", "destroyed"]           # hack/progress.h
    if {q["part"] for q in t["task"]} != {0, 1, 2}: sys.exit("events.toml: tasks for each of the three parts.")
    tasks = b"".join(struct.pack("<I2H4B", fits(q["text"], 170), q["need"], q["dp"], COUNTS.index(q["count"]), q["part"], 0, 0) for q in t["task"])
    return struct.pack("<3I4B2H", put(out), put(trials), put(tasks), len(t["event"]), len(weekly), len(once), len(t["task"]), first, 0), [speech("announcer", t["begins"])]


def city_data(rom, city, config, number, new, duelists, card, ids, string, put, field):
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
    PACK_LISTS.clear()
    for q in city["pack"]:
        l = some(lambda n: kind(n) == {"Trap": 21, "Spell": 22}[q["kind"]] if "kind" in q else plain(n) and TYPES[kind(n) - 1] in q["types"])
        if len(l) < 10: sys.exit(f"{q['name']}: too few cards.")
        sources.note("shop", len(packs), l); packs[q["name"]] = len(packs)
        PACK_LISTS.append(ids(l))
        shop += struct.pack("<2I2BH", string(q["name"]), PACK_LISTS[-1], 0x6B, 0, 0)
    for i, b in enumerate(config["boss"]): sources.note("shop", len(packs) + i, [card(c) for c in b["theme"]])
    for i, q in enumerate(city["challenge"]): sources.note("challenge", i, [card(q["prize"])])
    for i, b in enumerate(config["boss"]): shop += struct.pack("<2I2BH", string(b["pack"]), ids([card(c) for c in b["theme"]]), 0x6B, i + 1, 0)
    challenges = b""
    for q in city["challenge"]:
        r, what = rule_of(q)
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
        elif "convergence" in q: l = sets_of = [n for n in new.values() if n <= 1128 and n != new["Toon Kingdom"]]
        else: l = [n for n in new.values() if 1128 < n <= 1144]     # not the Gods
        lost = [n for n in l if n <= CARDS and n not in rare]
        if lost: sys.exit(f"{q['name']}: no pack holds {lost}")
        sets += struct.pack("<2I", string(q["name"]), ids(sorted(l)))
    if len(city["challenge"]) > 48 or len(city["collection"]) > 16: sys.exit("48 challenges and 16 collections at most.")
    steps = [next(i for i, b in enumerate(config["boss"]) if b["duelist"] == d) for d in city["ladder"]["order"]]
    if len(steps) != len(city["ladder"]["points"]) or len(steps) > 16: sys.exit("The ladder needs Life Points for each step.")
    out = bytes(first + [len(city["rank"]), len(city["challenge"]), len(packs) + len(config["boss"]), len(city["collection"]), len(steps)])
    out += struct.pack("<4I", put(b"".join(struct.pack("<IHxx", string(q["name"]), q["from"]) for q in city["rank"])), put(challenges), put(shop), put(sets))
    return out + bytes(steps).ljust(16, b"\0") + struct.pack("<16H", *city["ladder"]["points"], *[0] * (16 - len(steps))) + struct.pack("<I", put(economy_data(rom, config, number, new, duelists, card, ids, string, put, field, rare, single, kind, plain, packs, sets_of)))


def economy_data(rom, config, number, new, duelists, card, ids, string, put, field, rare, single, kind, plain, packs, convergence):
    """economy.toml as `Economy` in hack/economy.h"""
    e = tomllib.load(open(os.path.join(HERE, "economy.toml"), "rb"))
    ORDER = ("win", "strong", "major", "ghoul", "raid", "test", "match", "saturday", "cup", "championship_match", "championship", "boss_first", "boss_again", "friend", "ladder", "ladder_done",
             "challenge_first", "challenge_again", "collection", "old_point")
    if set(e["dp"]) != set(ORDER): sys.exit(f"economy.toml: [dp] needs exactly {ORDER}")
    who = {duelists.index(d): k for k, l in ((1, e["opponents"]["strong"]), (2, e["opponents"]["major"])) for d in l}
    shuffled = lambda l, salt: sorted(l, key=lambda n: hashlib.sha1(b"%d %d" % (n, salt)).digest())        # the same in every build
    COLOURS = dict(white=1, yellow=2, red=3, blue=4, green=5)
    NEEDS = {"": 0, "title": 1, "underground": 2, "boss": 3}
    def some(ranks, what): return [n for n in sorted(single) if ranks[0] <= rare[n] <= ranks[1] and (what == "any" or (plain(n) if what == "monster" else kind(n) == {"Trap": 21, "Spell": 22}[what]))]
    convergence = shuffled(convergence, 0)
    if len(convergence) != 41: sys.exit("41 Convergence Monsters are expected.")
    once, merchants, salt, rest = [], b"", 0, 0
    sources.note("hidden", 0, [card(e["underground"]["hidden_prize"])])
    for place, m in enumerate(e["merchant"]):
        ware = b""
        for w in m["ware"]:
            name, salt = 0, salt + 1
            if "pack" in w: k, l, name = 0, None, w["pack"]
            elif "packs" in w: k, l = 1, [packs[p] + 1 for p in w["packs"]]
            elif "single" in w: k, l = 2, shuffled(some(w["single"], w["kind"]), salt)
            elif "mix" in w: k, l, name = 0, some(w["mix"], "any"), w["name"]
            elif "convergence" in w: k, l, name = 3, convergence, e["convergence"]["pack"]
            elif "featured" in w: k, l = 4, convergence
            else: k, l = 5, [1]
            if l is not None and any(n in new.values() for n in l) and k not in (3, 4): sys.exit(f"{m['name']}: only the relics may be new cards.")
            if "mix" in w or k == 2: l = l if len(l) >= 8 else sys.exit(f"{m['name']}: too few cards: {w}")
            at = PACK_LISTS[packs[name]] if l is None else ids(l)
            if w.get("name") == "Black Case": rest = at
            row = m["ware"].index(w)
            if row > 15: sys.exit(f"{m['name']}: 16 wares at most.")
            if l is not None and k in (0, 2, 3, 4): sources.note({0: "mix", 2: "single", 3: "convergence", 4: "single"}[k], place << 4 | row, l)
            if "once" in w: once.append(w["once"])
            ware += struct.pack("<4B2H2I", k, w.get("once", 0), NEEDS[w.get("needs", "")], 0, w["price"], len(l or [0]), at, string(name) if name else 0)
        merchants += struct.pack("<3I4B", string(m["name"]), string(m["says"]), put(ware), len(m["ware"]), ord(m["letter"]), COLOURS[m["colour"]], NEEDS[m.get("needs", "")])
    if len(e["merchant"]) != 4 or len(once) != len(set(once)) or not set(once) <= set(range(1, 17)): sys.exit("economy.toml: four merchants, and `once` from 1 to 16, each only one time.")
    u = e["underground"]
    merchants += struct.pack("<3I4B", string(u["name"]), 0, 0, 0, ord(u["letter"]), COLOURS[u["colour"]], 0)
    decks = {d["list"]: d["duelist"] for d in tomllib.load(open(os.path.join(HERE, "opponents.toml"), "rb"))["deck"]}
    tiers = b""
    for t in e["tier"]:
        if len(t["lists"]) > 8: sys.exit("8 opponents for each tier at most.")
        tiers += struct.pack("<IH2B", string(t["name"]), t["stake"], len(t["lists"]), 0) + bytes(duelists.index(decks[l]) for l in t["lists"]).ljust(8, b"\0") + bytes(t["lists"]).ljust(8, b"\0")
    if len(e["tier"]) != 4: sys.exit("four tiers.")
    places, weeks = e["map"]["places"], e["map"]["weeks"]
    if len(places) != 14 or any(len(set(w)) != 5 for w in weeks): sys.exit("14 places, and five different ones in each week.")
    table = bytes(places.index(p) for w in weeks for p in w)
    prize = card(u["hidden_prize"])
    if prize in new.values(): sys.exit("The hidden champion's prize must be a card of the game.")
    # where the game draws the right one of the two marks of each place, seen in the running game from every place
    SPOTS = [(80, 68), (92, 36), (136, 48), (128, 80), (120, 112), (48, 124), (32, 88), (32, 52), (48, 16), (100, 4), (144, 16), (192, 24), (176, 56), (176, 88)]
    out = struct.pack("<20H", *(e["dp"][k] for k in ORDER)) + bytes(who.get(k, 0) for k in range(24))
    out += struct.pack("<8I", put(struct.pack("<14I", *map(string, places))), put(table), put(merchants), put(tiers), field("underground"), rest, ids(some([4, 7], "any")), 0x8000000 + added_cards.ENGLISH)
    return out + struct.pack("<4B2H", len(weeks), len(e["tier"]), u["hidden_after"], 0, prize, 0) + b"".join(map(bytes, SPOTS))


PACK_LISTS = []                                                     # address of the cards of each pack in city.toml


def u8_deck(rom, k): return rom[0x174316 + rom[0x1742E8 + 2 * k - 2]]   # the duelist's usual deck, which also chooses the music


if __name__ == "__main__":
    if len(sys.argv) != 3: sys.exit(__doc__)
    out = patch(open(sys.argv[1], "rb").read())
    open(sys.argv[2], "wb").write(out)
    print("written:", sys.argv[2])
