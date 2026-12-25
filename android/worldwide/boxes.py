"""The three deck boxes a new game offers: their names on them, and the black one in blue. Used by make_wwe.py.

A picture of the game: number of colours (4 x u16), colours, number of tiles (4 x u16), tiles with 8 bits a pixel, number of places (4 x u16),
places: x + 256 * y in tiles, tile. The three share one palette; each may have 70 tiles, one for every place."""
import struct

BOXES = (0x97D78C, 0x97E9FC, 0x97FBAC)                              # from the left: black, red, green
W, H = 7, 10                                                        # tiles
LETTERS = dict(A="0110 1001 1111 1001 1001", E="1111 1000 1110 1000 1111", F="1111 1000 1110 1000 1000", H="1001 1001 1111 1001 1001", I="111 010 010 010 111",
               R="1110 1001 1110 1010 1001", T="11111 00100 00100 00100 00100", W="10001 10001 10101 10101 01010")
SIZE = 8 + 512 + 8 + 64 * W * H + 8 + 4 * W * H


def lay(rom, at, names, pointer):
    """names: for the boxes from the left. at: free space for the three pictures. pointer(old, new) changes the game's references. -> the end"""
    u16 = lambda a: struct.unpack_from("<H", rom, a)[0]
    palette = [u16(BOXES[0] + 8 + 2 * i) for i in range(256)]
    rgb = lambda c: (c & 31, c >> 5 & 31, c >> 10 & 31)
    pictures, used = [], {0}
    for a in BOXES:
        assert [u16(a + 2 * i) for i in range(4)] == [256] * 4 and [u16(a + 8 + 2 * i) for i in range(256)] == palette
        tiles = u16(a + 520); data = a + 528; places = data + 64 * tiles
        used |= set(rom[data:places])
        assert u16(places) == W * H
        p = {}
        for i in range(W * H):
            place, tile = struct.unpack_from("<HH", rom, places + 8 + 4 * i)
            for k in range(64): p[(place & 63) * 8 + k % 8, (place >> 8) * 8 + k // 8] = rom[data + 64 * tile + k]
        pictures.append(p)
    free = [i for i in range(255, 0, -1) if i not in used]
    def colour(c):
        v = c[0] | c[1] << 5 | c[2] << 10
        if v not in palette[1:] or palette.index(v) not in used: i = free.pop(); palette[i] = v; used.add(i)
        return next(i for i in used if i and palette[i] == v)
    # the first box: the red one with red and blue exchanged where it is not wood
    blue = dict(pictures[1])
    for (x, y), i in pictures[1].items():
        r, g, b = rgb(palette[i])
        if (y >= 45 or x >= 45 and y >= 31 - (x - 44) * 6 // 8) and r > g + 3 and r > b + 3: blue[x, y] = colour((g, min(31, b + 2), min(31, r + 2)))
    pictures[0] = blue
    white, dark = colour((31, 31, 31)), colour((2, 2, 2))
    for p, name in zip(pictures, names):
        width = sum(len(LETTERS[c].split()[0]) + 1 for c in name) - 1
        x = 22 - width // 2
        for pass_, (dx, dy, i) in enumerate(((1, 1, dark), (0, 0, white))):
            left = x
            for c in name:
                rows = LETTERS[c].split()
                for row in range(10):
                    for k, bit in enumerate(rows[row // 2]):
                        if bit == "1": p[left + k + dx, 49 + row + dy] = i
                left += len(rows[0]) + 1
    for a, p in zip(BOXES, pictures):
        assert not bytes(rom[at:at + SIZE]).strip(b"\0\xff")
        out = struct.pack("<4H256H4H", *[256] * 4, *palette, *[W * H] * 4)
        out += b"".join(bytes(p[tx * 8 + k % 8, ty * 8 + k // 8] for k in range(64)) for ty in range(H) for tx in range(W))
        out += struct.pack("<4H", *[W * H] * 4) + b"".join(struct.pack("<HH", tx | ty << 8, ty * W + tx) for ty in range(H) for tx in range(W))
        rom[at:at + SIZE] = out
        pointer(0x8000000 + a, 0x8000000 + at)
        at += SIZE
    return at
