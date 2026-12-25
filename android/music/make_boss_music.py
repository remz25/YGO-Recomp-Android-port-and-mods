"""Makes the boss music file from your own ROM of Yu-Gi-Oh! Worldwide Edition - Stairway to the Destined Duel (USA).

    apt install libretro-mgba; pip install numpy
    python3 music/make_boss_music.py worldwide_edition.gba boss-music.wctmusic

It runs the game in mGBA, asks the game's own sound driver for the themes of Yugi, Kaiba and Bakura, records each for a little more than
two rounds and cuts out one round. The file holds the game's music: it is for the owner of the ROM and belongs neither in this
repository nor in the app. Format: see native/boss_music.cpp. How the songs were found: research/boss-music.md.
"""
import ctypes as C, hashlib, struct, sys, zlib
import numpy as np

CORE = "/usr/lib/x86_64-linux-gnu/libretro/mgba_libretro.so"
SHA1 = "53d4ae06d1b605f8925c53d6c585478d73ff55c0"
DRIVER = 0x03005110                             # the sound driver's variables: +0x18A the song asked for, +0x194 no fade-in
SONGS = (("Yugi", 15, 93), ("Kaiba", 9, 86), ("Bakura", 14, 62))        # in the file's order; number in the game, about how many seconds a round takes
RATE = 32768


class Info(C.Structure):
    _fields_ = [("path", C.c_char_p), ("data", C.c_void_p), ("size", C.c_size_t), ("meta", C.c_char_p)]


class Range(C.Structure):
    _fields_ = [("flags", C.c_uint64), ("ptr", C.c_void_p), ("offset", C.c_size_t), ("start", C.c_size_t), ("select", C.c_size_t),
                ("disconnect", C.c_size_t), ("len", C.c_size_t), ("space", C.c_char_p)]


class Ranges(C.Structure):
    _fields_ = [("ranges", C.POINTER(Range)), ("count", C.c_uint)]


class Game:
    def __init__(self, rom):
        self.sound, self.work_ram, self.buffer = [], 0, C.create_string_buffer(rom, len(rom))
        T, core = C.CFUNCTYPE, C.CDLL(CORE)

        def environment(command, data):
            if command & 0xFFFF in (9, 31):
                C.cast(data, C.POINTER(C.c_char_p))[0] = b"/tmp"
                return True
            if command & 0xFFFF == 36:
                ranges = C.cast(data, C.POINTER(Ranges))[0]
                for r in ranges.ranges[:ranges.count]:
                    if r.start == 0x03000000:
                        self.work_ram = r.ptr + r.offset
                return True
            return False

        def batch(data, frames):
            self.sound.append(C.string_at(data, 4 * frames))
            return frames

        self.callbacks = (T(C.c_bool, C.c_uint, C.c_void_p)(environment), T(None, C.c_void_p, C.c_uint, C.c_uint, C.c_size_t)(lambda *_: None),
                          T(C.c_size_t, C.c_void_p, C.c_size_t)(batch), T(None, C.c_int16, C.c_int16)(lambda *_: None),
                          T(None)(lambda: None), T(C.c_int16, *[C.c_uint] * 4)(lambda *_: 0))
        for name, f in zip(("environment", "video_refresh", "audio_sample_batch", "audio_sample", "input_poll", "input_state"), self.callbacks):
            getattr(core, "retro_set_" + name)(f)
        core.retro_init()
        if not core.retro_load_game(C.byref(Info(b"game.gba", C.cast(self.buffer, C.c_void_p), len(rom), None))):
            sys.exit("mGBA does not take the ROM")
        self.core = core

    def run(self, seconds):
        self.sound.clear()
        for _ in range(int(seconds * 59.7275)):
            self.core.retro_run()
        return np.frombuffer(b"".join(self.sound), "<i2").reshape(-1, 2)[:, 0].astype(np.float64)      # both sides are the same

    def play(self, song):
        C.memmove(self.work_ram + DRIVER - 0x03000000 + 0x18A, struct.pack("<H", song), 2)
        C.memmove(self.work_ram + DRIVER - 0x03000000 + 0x194, b"\0", 1)


def shift(x, at, length, near, reach):
    """How far after x[at:at+length] the same passage comes again: the best place within `near` +- `reach`."""
    size = 1 << int(np.ceil(np.log2(2 * reach + 2 * length)))
    a, b = x[at:at + length], x[at + near - reach:at + near + reach + length]
    score = np.fft.irfft(np.fft.rfft(b, size) * np.conj(np.fft.rfft(a, size)), size)[:2 * reach]
    return near - reach + int(np.argmax(score))


def one_round(x, seconds):
    """The second round, so that what still sounds from the end is under the beginning; its last 30 ms fade into those before it."""
    near = shift(x, 5 * RATE, 8 * RATE, seconds * RATE, 2 * RATE)
    first, w = near, RATE * 30 // 1000
    length = shift(x, first, RATE // 4, near, 400)
    out, ramp = x[first:first + length].copy(), np.linspace(0, 1, w)
    out[-w:] = out[-w:] * (1 - ramp) + x[first - w:first] * ramp
    return np.clip(np.rint(out), -32768, 32767).astype(int)


STEPS = [7, 8, 9, 10, 11, 12, 13, 14, 16, 17, 19, 21, 23, 25, 28, 31, 34, 37, 41, 45, 50, 55, 60, 66, 73, 80, 88, 97, 107, 118, 130, 143, 157, 173, 190, 209,
         230, 253, 279, 307, 337, 371, 408, 449, 494, 544, 598, 658, 724, 796, 876, 963, 1060, 1166, 1282, 1411, 1552, 1707, 1878, 2066, 2272, 2499, 2749,
         3024, 3327, 3660, 4026, 4428, 4871, 5358, 5894, 6484, 7132, 7845, 8630, 9493, 10442, 11487, 12635, 13899, 15289, 16818, 18500, 20350, 22385,
         24623, 27086, 29794, 32767]


def adpcm(samples):
    """IMA ADPCM, four bits a sample, low half first. Every round begins with value 0 and step 40."""
    value, index, codes = 0, 40, bytearray()
    for s in samples:
        step, d = STEPS[index], s - value
        code = 8 if d < 0 else 0
        d = abs(d)
        code |= min(7, d * 4 // step)
        change = step >> 3
        if code & 4: change += step
        if code & 2: change += step >> 1
        if code & 1: change += step >> 2
        value = max(-32768, min(32767, value - change if code & 8 else value + change))
        index = max(0, min(88, index + (-1, -1, -1, -1, 2, 4, 6, 8)[code & 7]))
        codes.append(code)
    if len(codes) & 1:
        codes.append(0)
    return bytes(a | b << 4 for a, b in zip(codes[::2], codes[1::2]))


def main():
    rom = open(sys.argv[1], "rb").read()
    if hashlib.sha1(rom).hexdigest() != SHA1:
        sys.exit("This is not the American ROM (unzipped, 16 MB) of Worldwide Edition.")
    game, themes = Game(rom), []
    game.run(12)                                # past the logos: the driver is ready
    for name, song, seconds in SONGS:
        game.play(song)
        x = one_round(game.run(2 * seconds + 5), seconds)
        if x.std() < 500 or abs(len(x) / RATE - seconds) > 1.5:
            sys.exit(f"{name}'s theme was not recorded properly")
        print(f"{name}: {len(x) / RATE:.2f} s, loudness {x.std():.0f}, peak {abs(x).max()}")
        themes.append((len(x), adpcm(x.tolist())))
    head, at = b"", 16 + 8 * len(themes)
    for length, data in themes:
        head += struct.pack("<2I", at, length)
        at += len(data)
    body = head + b"".join(data for _, data in themes)
    with open(sys.argv[2], "wb") as f:
        f.write(struct.pack("<4s3I", b"WCTM", 1, len(themes), zlib.crc32(body)) + body)


if __name__ == "__main__":
    main()
