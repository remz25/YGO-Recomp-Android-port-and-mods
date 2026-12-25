"""Lays the card animations of the 2004 version (../gba/effects.py, ../gba/films.xz) into the ROM of Worldwide Edition: from 16 MB on,

    0x1000000  Raigeki's pictures, its sound, that sound's end; where the films are      (hack/pictures.c: RAIGEKI_AT, FILMS_AT)
    0x1000010  a way in for each card, 64 bytes: the effect table calls it in place of the effect's routine
    0x1000800  Raigeki's pictures and sound, then the films"""
import lzma, os, struct
import numpy as np
import effects, make_gba

HERE = os.path.dirname(os.path.abspath(__file__))
AT, WAYS, DATA, SIZE = 0x1000000, 0x1000010, 0x1000800, 0x2000000
RATE = 16777216 / 839                                               # of this game's sound; 2004: 798
MIXER = 0x9452C
# card: the film of a 2004 card, by its routine and ID there (../native/card_effects.cpp)
FILMS = {"Dark Hole": (0x42C14, 0), "Heavy Storm": (0x47F44, 0), "Monster Reborn": (0x464CC, 0), "Harpie's Feather Duster": (0x44460, 0), "Mirror Force": (0x47BA8, 0x1317),
         "Magic Cylinder": (0x47BA8, 0x1404), "Pot of Greed": (0x46584, 0x12EC), "Swords of Revealing Light": (0x42F40, 0), "Torrential Tribute": (0x460E0, 0),
         "Bell of Destruction": (0x451E0, 0x138D), "Mystical Space Typhoon": (0x43A4C, 0x132D), "Solemn Judgment": (0x4776C, 0), "Trap Hole": (0x462CC, 0x12E4),
         "Change of Heart": (0x4767C, 0x12FC), "Graceful Charity": (0x45E18, 0), "Sparks": (0x42DE4, 0x10FD), "Hinotama": (0x42DE4, 0x10FE), "Final Flame": (0x42DE4, 0x10FF),
         "Ookazi": (0x42DE4, 0x1100), "Tremendous Fire": (0x42DE4, 0x1101), "Raimei": (0x42DE4, 0x12E9), "Call Of The Haunted": (0x48C1C, 0), "Premature Burial": (0x48C1C, 0)}
MOVABLE = {0xB5, 0xB4, 0x46, 0xB0, 0x1C, 0x04, 0x20, 0x79, 0x78, 0x88, 0x24, 0x21, 0x23, 0x80, 0x0C, 0x06}     # high bytes of instructions that do the same anywhere


def slower(sound):
    """The sound at this game's rate."""
    x = np.frombuffer(sound, "i1").astype(float)
    n = int(len(x) * RATE / effects.RATE)
    y = np.fft.irfft(np.fft.rfft(x)[:n // 2 + 1], n) * n / len(x)
    return np.clip(np.rint(y), -128, 127).astype("i1").tobytes()


def lay(rom, table, count, number, id_of, raigeki, film_step, mixer):
    """`table`: where the effect table is. -> the ROM with them"""
    films = lzma.decompress(open(os.path.join(HERE, "../gba/films.xz"), "rb").read())
    entries, at = {}, 0
    while True:
        routine, card, *rest = struct.unpack_from("<I2H4I", films, at)
        if not routine: break
        entries[routine - 0x8000000, card] = rest; at += 24
    data, places = bytearray(), {}

    def put(key, make):
        if key not in places:
            data.extend(bytes(-len(data) % 4)); places[key] = len(data); data.extend(make())
        return places[key]
    # A film's end is where the next thing begins: they and the sounds lie one behind the other.
    begins = sorted({p for e in entries.values() for p in e[1:4]} | {len(films)})
    film = lambda p: put(p, lambda: films[p:begins[begins.index(p) + 1]])
    pictures, thunder = effects.raigeki(), slower(effects.thunder())
    list_, ways = b"", b""
    size = 24 * (len(FILMS) + 1)
    data.extend(bytes(size))
    ids = {struct.unpack_from("<I", rom, table + 24 * i)[0]: table + 24 * i for i in range(count)}
    for n, card in enumerate(["Raigeki", *FILMS]):
        entry = ids[id_of(number[card])]
        routine = struct.unpack_from("<I", rom, entry + 4)[0]
        there = bytes(rom[routine - 0x8000001:][:8])
        assert routine & 1 and set(there[1::2]) <= MOVABLE, (card, there.hex())
        if n:
            place, you, other, sound, end = entries[FILMS[card]]
            s = slower(films[sound:end])
            at = put(("sound", sound), lambda: s)
            list_ += struct.pack("<I2H4I", routine - 1, id_of(number[card]), place, film(you), film(other), at, at + len(s))
        ways += make_gba.stub(routine - 1, there, film_step if n else raigeki).ljust(64, b"\0")
        struct.pack_into("<I", rom, entry + 4, 0x8000000 + WAYS + 64 * n | 1)
    assert WAYS + len(ways) <= DATA
    data[:len(list_)] = list_
    out = bytearray(rom)
    own = pictures + thunder; own += bytes(-len(own) % 4)
    struct.pack_into("<4I", out, AT, *(0x8000000 + DATA + n for n in (0, len(pictures), len(pictures) + len(thunder), len(own))))
    out[WAYS:WAYS + len(ways)] = ways
    end = DATA + len(own) + len(data)
    assert not bytes(rom[AT:end]).strip(b"\0"), "The space for the animations is not free."
    out[DATA:end] = own + data
    assert len(out) == SIZE
    assert out[MIXER:MIXER + 8].hex() == "f05fbde81eff2fe1", out[MIXER:MIXER + 8].hex()
    out[MIXER:MIXER + 8] = struct.pack("<2I", 0xE51FF004, mixer)    # ldr pc, [pc, #-4]
    return out
