"""Makes the game as a plain ROM for GBA emulators from your own ROMs: all cards, effects and modes, each card's picture on the small
cards of a duel and, with the ROM of Worldwide Edition (USA), the boss music.

    apt install libretro-mgba               (only for the music)
    pip install numpy
    python3 gba/make_gba.py wct2004_europe.gba out.gba [worldwide_edition.gba]

It has 32 MB. The result holds both games: it is for the owner of the ROMs and belongs neither in this
repository nor anywhere public. How it works: research/gba-rom.md.
"""
import hashlib, lzma, pathlib, struct, sys
import numpy as np
import effects

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "music"))
PATCH = HERE.parent / "payload/mods/card-patches/BYWP/new-cards.ips"
SHA1 = "97a2e7cf6613538216dc807ae5ed92eaa4b9d7a8"
CARDS, PALETTES, PICTURES, PICTURE_SIZE = 1138, 0x9A34C, 0xBDC4C, 4320
CODE_AT, TRACKS_AT, EFFECTS_AT, THUMBS_AT, PICTURES_AT, MUSIC_AT = 0xDC0000, 0xDD0000, 0xDD0020, 0xE00000, 0xE80000, 0x1000000
FILMS_AT, STUBS_AT = 0x1800000, 0xDD0800        # the other animations, by films.py; the way into them
W, H, COLOURS = 16, 25, 11                      # hack.c: Thumb
RATE, BLOCK = 16777216 / 798, 16                # the game's sound driver
LOUDNESS = 15.0                                 # of 127, about as loud as the game's own duel music
# (ROM offset, what is there, how many bytes our jump takes, entry in hack.s's table)
HOOKS = [(0x7AB50, "10b512040004000c", 2), (0x83F0C, "f0b50904090c1204", 3), (0x83068, "f0b53a4c3a482218", 5),
         (0x42CB0, "70b5041c04202179", 7)]
FACES = [(0x7BC10, 0, 8), (0x7BC64, 1, 9)]      # frame.s is there already: entry, and where it goes on
SCALED = (0x84610, "f0b557464e464546e0b481b009040c0c")
MIXER = (0x991B8, "d0d08de2dc029fe5")


def u32(rom, at): return struct.unpack_from("<I", rom, at)[0]


def apply(rom, patch):
    out, at = bytearray(rom), 5
    while patch[at:at + 3] != b"EOF":
        to, size = int.from_bytes(patch[at:at + 3], "big"), int.from_bytes(patch[at + 3:at + 5], "big")
        assert size, "a run: make_patch.py writes none"
        out[to:to + size] = patch[at + 5:at + 5 + size]
        at += 5 + size
    return out


WEIGHTS = np.array([3, 4, 2], np.float64)


def thumb(rom, card):
    """72x80 -> 16x25 with 11 colours, as ../native/card_art.cpp: averaged, sharpened, colours far apart at first and then settled."""
    colours = np.frombuffer(rom, "<u2", 64, PALETTES + 128 * card)
    bits = np.unpackbits(np.frombuffer(rom, "u1", PICTURE_SIZE, PICTURES + PICTURE_SIZE * card), bitorder="little").reshape(-1, 6)
    index = (bits * (1 << np.arange(6))).sum(1).reshape(10, 9, 8, 8).transpose(0, 2, 1, 3).reshape(80, 72)
    c = colours[index]
    full = np.stack([c & 31, c >> 5 & 31, c >> 10 & 31], -1).astype(np.float64)
    cell = 80 / H
    left = (72 - cell * W) / 2
    small = np.array([[full[y * 80 // H:(y + 1) * 80 // H, int(left + x * cell):int(left + (x + 1) * cell)].mean((0, 1)) for x in range(W)] for y in range(H)])
    p = np.pad(small, ((1, 1), (1, 1), (0, 0)), "edge")
    around = (p[1:-1, :-2] + p[1:-1, 2:] + p[:-2, 1:-1] + p[2:, 1:-1]) / 4
    pixels = np.clip(small + 0.6 * (small - around), 0, 31).reshape(-1, 3)
    off = lambda chosen: (((pixels[:, None] - np.array(chosen)[None]) ** 2) * WEIGHTS).sum(-1)
    chosen = [pixels[0]]
    while len(chosen) < COLOURS:
        chosen.append(pixels[off(chosen).min(1).argmax()])
    for _ in range(8):
        near = off(chosen).argmin(1)
        chosen = [pixels[near == k].mean(0) if (near == k).any() else chosen[k] for k in range(COLOURS)]
    row = np.rint(np.array(chosen)).astype(int)
    near = off(row).argmin(1)
    count = np.minimum(255, np.bincount(near, minlength=COLOURS))
    return struct.pack("<11H11B3x", *(row[:, 0] | row[:, 1] << 5 | row[:, 2] << 10), *count) + (near[::2] | near[1::2] << 4).astype("u1").tobytes()


def music(rom, at):
    """(the table of tracks, their samples): 8 bits at the rate of the game's own driver, each a whole number of its blocks."""
    from make_boss_music import Game, SONGS, RATE as FROM, SHA1 as OTHER, one_round
    if hashlib.sha1(rom).hexdigest() != OTHER:
        sys.exit("This is not the American ROM (unzipped, 16 MB) of Worldwide Edition.")
    game, table, data = Game(rom), b"", bytearray()
    game.run(12)
    for name, song, seconds in SONGS:
        game.play(song)
        x = one_round(game.run(2 * seconds + 5), seconds).astype(np.float64)
        if x.std() < 500 or abs(len(x) / FROM - seconds) > 1.5:
            sys.exit(f"{name}'s theme was not recorded properly")
        n = round(len(x) / FROM * RATE / BLOCK) * BLOCK
        spectrum = np.fft.rfft(x)                                       # one round is a circle: no edges
        keep = min(len(spectrum), n // 2)
        y = np.fft.irfft(np.r_[spectrum[:keep], np.zeros(n // 2 + 1 - keep)], n)
        y *= LOUDNESS / y.std()
        out, error = np.empty(n, np.int8), 0.0                          # what rounding loses goes into the next sample: less hiss
        for i, v in enumerate(y.tolist()):
            want = v + error
            q = max(-80, min(80, round(want)))
            error = max(-1.0, min(1.0, want - q)) * 0.8
            out[i] = q
        table += struct.pack("<2I", 0x8000000 + at + len(data), 0x8000000 + at + len(data) + n)
        data += out.tobytes()
        print(f"{name}: {n / RATE:.2f} s, peak {abs(out.astype(int)).max()}")
    return table, bytes(data)


def stub(routine, there, film_step):
    """Thumb code that asks film_step(effect, routine) first; if that is not 0 the effect has to wait, else it goes on as ever."""
    code = [0xB507, 0x490A, 0x4B0A, 0xF000, 0xF806,                     # push {r0-r2, lr}; ldr r1, =routine; ldr r3, =film_step; bl 1f
            0x0003, 0xBC07, 0x2B00, 0xD002,                             # movs r3, r0; pop {r0-r2}; cmp r3, #0; beq 2f
            0xBC08, 0x2080, 0x4718,                                     # pop {r3}; movs r0, #0x80; 1: bx r3
            0xBC08, 0x469E]                                             # 2: pop {r3}; mov lr, r3; then what our jump took the place of
    on = [0xB403, 0x4803, 0x9001, 0xBD01]                               # push {r0, r1}; ldr r0, =routine + 8; str r0, [sp, #4]; pop {r0, pc}
    return struct.pack("<14H", *code) + there + struct.pack("<4H3I", *on, routine, film_step, routine + 8 | 1)


# The first 8 bytes of each effect's routine; nothing in them depends on where it stands.
ROUTINES = {0x42C14: "70b5051c04202979", 0x47F44: "f0b5474680b481b0", 0x464CC: "30b583b0041c0420", 0x44460: "70b5061c04203179",
            0x47BA8: "f0b557464e464546", 0x46584: "10b5021c00230420", 0x42F40: "f0b5071c04203979", 0x460E0: "f0b5474680b4051c",
            0x451E0: "f0b5474680b4041c", 0x43A4C: "f0b5474680b4041c", 0x4776C: "10b5041c0a1c0420", 0x462CC: "f0b5051cae79e888",
            0x50204: "30b5031c9d79d888", 0x4767C: "f0b5051c04202979", 0x45E18: "00b5011c04200a79", 0x42DE4: "30b5041c04202179",
            0x48C1C: "f0b54f464646c0b4"}


def main():
    if len(sys.argv) not in (3, 4):
        sys.exit(__doc__)
    rom = pathlib.Path(sys.argv[1]).read_bytes()
    if hashlib.sha1(rom).hexdigest() != SHA1:
        sys.exit("This is not the European ROM (unzipped, 16 MB) of World Championship Tournament 2004.")
    out, code = apply(rom, PATCH.read_bytes()), bytearray((HERE / "hack.bin").read_bytes())

    def lay(at, data):
        assert not any(out[at:at + len(data)]), hex(at)
        out[at:at + len(data)] = data

    def expect(at, there):
        assert out[at:at + len(there) // 2].hex() == there, hex(at)

    for at, entry, on in FACES:
        assert out[at:at + 4].hex() == "004b1847", hex(at)              # ldr r3, [pc]; bx r3
        struct.pack_into("<I", code, 4 * on, u32(out, at + 4))
        struct.pack_into("<I", out, at + 4, u32(code, 4 * entry))
    for at, there, entry in HOOKS:
        expect(at, there)
        out[at:at + 8] = bytes.fromhex("004b1847") + struct.pack("<I", u32(code, 4 * entry))
    expect(*SCALED)                                                     # push {r3}; ldr r3, [pc, #8]; mov r12, r3; pop {r3}; bx r12
    out[SCALED[0]:SCALED[0] + 16] = bytes.fromhex("08b4024b9c4608bc6047c046") + struct.pack("<I", u32(code, 4 * 4))
    expect(*MIXER)                                                      # ldr pc, [pc, #-4]; the game copies its mixer to work memory
    out[MIXER[0]:MIXER[0] + 8] = bytes.fromhex("04f01fe5") + struct.pack("<I", u32(code, 4 * 6))
    lay(CODE_AT, code)
    assert len(code) <= TRACKS_AT - CODE_AT
    lay(THUMBS_AT, b"".join(thumb(out, card) for card in range(CARDS)))
    drawings, sound = effects.raigeki(), effects.thunder()
    lay(PICTURES_AT, drawings + sound)
    lay(EFFECTS_AT, struct.pack("<3I", *(0x8000000 + PICTURES_AT + n for n in (0, len(drawings), len(drawings) + len(sound)))))
    films = lzma.decompress((HERE / "films.xz").read_bytes())
    wanted = set()
    for at in range(0, len(films), 24):
        if not u32(films, at): break
        wanted.add(u32(films, at) - 0x8000000)
    assert wanted == set(ROUTINES)
    for n, (at, there) in enumerate(ROUTINES.items()):
        expect(at, there)
        lay(STUBS_AT + 64 * n, stub(0x8000000 + at, bytes(out[at:at + 8]), u32(code, 4 * 10)))
        out[at:at + 8] = bytes.fromhex("004b1847") + struct.pack("<I", 0x8000000 + STUBS_AT + 64 * n | 1)
    lay(EFFECTS_AT + 12, struct.pack("<I", 0x8000000 + FILMS_AT))
    if len(sys.argv) == 4:
        table, data = music(pathlib.Path(sys.argv[3]).read_bytes(), MUSIC_AT)
        lay(TRACKS_AT, table)
        out += data
        assert len(out) <= FILMS_AT
    out += bytes(FILMS_AT - len(out)) + films
    assert len(out) <= 0x2000000
    out += bytes(0x2000000 - len(out))
    pathlib.Path(sys.argv[2]).write_bytes(out)
    print(f"wrote {sys.argv[2]} ({len(out) >> 20} MB)")


if __name__ == "__main__":
    main()
