"""Test of the Championship's decks: builds every opponent's deck with the game's own routine in a CPU emulator.

    pip install unicorn
    python3 cards/tests/championship_decks.py path/to/your_rom.gba

Campaign: the same deck as without the hook. Championship: the list of championship.toml is in it; opponents not listed
there have the deck of the original game, whatever they play in the campaign (campaign_decks.toml).
"""
import collections, struct, sys, tomllib
import championship_emulator as emulator
from championship_emulator import *

HOOK, BUILD, MODE, CAMPAIGN = 0x74798, 0x8074818, ENTRY(2) | 1, 0x802F319
PLAYER = 0x201BFB4 + 0x13C4
patched, original = ROM, bytearray(ROM)
original[HOOK:HOOK + 8] = open(sys.argv[1], "rb").read()[HOOK:HOOK + 8]


untouched = open(sys.argv[1], "rb").read()                       # the game's own table of decks
own = bytearray(original)
own[0xC483EC:0xC483EC + 12 * 29] = untouched[0xC483EC:0xC483EC + 12 * 29]


def deck(rom, mode, opponent):
    emulator.ROM = bytes(rom)
    g = G()
    g.w(0x3000040, struct.pack("<I", 1234 + opponent))
    g.w(0x3000290, struct.pack("<I", mode))
    g.call(BUILD, opponent)
    count, fusion = g.r(PLAYER + 3, 1)[0], g.r(PLAYER + 5, 1)[0]
    word = lambda at: struct.unpack("<H", g.r(at, 2))[0] & 0x7FFF
    cards = collections.Counter(word(PLAYER + 0x924 + 8 * i) for i in range(count))
    cards.update(word(PLAYER + 0xE24 + 8 * i) for i in range(fusion))
    return cards, count, fusion, g.r(0x20154F4, 4), g.r(PLAYER, 0x13C4)


names = {}
for i in range(1138):
    at = 0x56E00C + struct.unpack_from("<I", patched, 0x58ACF4 + 4 * (6 * i + 1))[0]
    names.setdefault(patched[at:patched.index(0, at)].decode("cp1252"), i + 1)
settings = {d["opponent"]: d for d in tomllib.loads((HERE / "championship.toml").read_text("utf-8"))["deck"]}
for o in range(1, 29):
    before, now, there = deck(original, CAMPAIGN, o), deck(patched, CAMPAIGN, o), deck(patched, MODE, o)
    assert before == now, o
    assert there[3] == before[3] and there[1] >= 40, (o, there[1:4], before[1:4])
    game = deck(own, CAMPAIGN, o)
    if o not in settings:
        assert there == game
        continue
    s = settings[o]
    for card, n in {**s.get("cards", {}), **s.get("add", {})}.items():
        assert there[0][names[card]] >= n, (o, card, there[0][names[card]])
    if "cards" in s and sum(s["cards"].values()) >= 40:
        assert there[0] == collections.Counter({names[c]: n for c, n in s["cards"].items()})
    assert max(there[0].values()) <= 3 or max(game[0].values()) > 3, (o, there[0].most_common(3))
    print(o, there[1], "+", there[2], "cards", end="; ")
print("\ncampaign decks the same without the hook: 28, Championship decks ok:", len(settings))
