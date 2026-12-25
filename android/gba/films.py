"""The card animations as films of sprites for hack.c: films.cpp runs the app's own drawing code, this turns its pictures into what the GBA can show.

python3 films.py films.xz [sheets/]     needs a C++ compiler and the gbarecomp folder beside this repository (GBARECOMP=... if elsewhere)

Thirty drawings a second. Each is made of 16x16 pieces: sharp ones (4 tiles) where there is detail, others at half the size (1 tile), which the GBA doubles.
Light is added to the picture below; what hides it (a pot, a gravestone) is made of solid sprites with colours of their own.

films.xz, unpacked: entries of 24 bytes {routine, card, 1 = around its target or 2 = moves with the field, film if you play it, film if the opponent does, sound, its end}, the last one 0; places count from the start of the file.
A film: u16 length in frames, u8 drawings, u8 most blocks of 16 tiles in one, s8 light[128] (above 0 darker, below brighter), u32 place of each drawing.
A drawing: u16 sprites, u16 tiles, 2 x 16 colours, u32 sprites {x:4, y:4 in 16 pixels, solid:1, half:1, 32x32:1, -:5, tile:16}, tiles."""
import lzma, os, pathlib, struct, subprocess, sys, tempfile
from concurrent.futures import ProcessPoolExecutor
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
RATE = 16777216 / 798
TILES, SPRITES, FADE = 192, 100, 8              # of a drawing; frames in which hack.c lets it fade
FIELD = np.array((0.46, 0.48, 0.52))            # the duel field on average, for judging what will be seen: blue and white, so grey
BAYER = (np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) + 0.5) / 16 - 0.5


def render(folder):
    core = pathlib.Path(os.environ.get("GBARECOMP", HERE.parents[2] / "gbarecomp"))
    include = [HERE.parent / "native", core / "src/runtime", core / "src/gba", core / "src/armv4t", core / "external/shared-cores/recomp-presentation-core/include"]
    subprocess.run([os.environ.get("CXX", "c++"), "-O2", "-std=c++17", *(f"-I{i}" for i in include), str(HERE / "films.cpp"), "-o", folder + "/films"], check=True)
    subprocess.run([folder + "/films", folder], check=True)


def light_of(wash, length):
    out = np.zeros(128, "i1")
    for t in range(length):
        through, light = wash[t]
        seen = 0.5 * through + light            # of a middling grey
        v = 16 * (1 - seen / 0.5) if seen < 0.5 else -16 * (seen - 0.5) / 0.5
        out[t] = round(float(np.clip(v, -10, 10)) * min(1, (length - 1 - t) / FADE))
    return out


def shrink(a):
    return a.reshape(a.shape[0] // 2, 2, a.shape[1] // 2, 2, *a.shape[2:]).mean((1, 3))


def grow(a):
    return a.repeat(2, 0).repeat(2, 1)


def blocks(a, n=16):                            # sum over n x n pixels
    return a.reshape(a.shape[0] // n, n, a.shape[1] // n, n).sum((1, 3))


def colours_for(pixels, weight, before):
    """15 colours by k-means, starting from the last drawing's, so that they do not jump."""
    if not len(pixels): return before if before is not None else np.zeros((15, 3))
    bins, back = np.unique((pixels * 31 + 0.5).astype(int) @ np.array((1, 32, 1024)), return_inverse=True)
    w = np.bincount(back.ravel(), weight)
    p = np.stack([np.bincount(back.ravel(), weight * pixels[:, k]) / np.maximum(w, 1e-9) for k in range(3)], 1)
    centre = before
    if centre is None:
        centre = [p[np.argmax(w)]]
        for _ in range(14):
            away = np.min([((p - c) ** 2).sum(1) for c in centre], 0)
            centre.append(p[np.argmax(away * np.sqrt(w))])
        centre = np.array(centre)
    centre = centre.copy()
    for _ in range(8):
        d = ((p[:, None] - centre[None]) ** 2).sum(-1)
        near = d.argmin(1)
        for k in range(15):
            m = near == k
            centre[k] = (w[m, None] * p[m]).sum(0) / w[m].sum() if m.any() and w[m].sum() > 0 else p[np.argmax(d.min(1) * w)]
    return centre


def as_tiles(index):                            # 8n x 8m colour numbers -> 4 bits a pixel, tile after tile
    h, w = index.shape
    t = index.reshape(h // 8, 8, w // 8, 8).transpose(0, 2, 1, 3).reshape(-1, 8, 8).astype("u1")
    return (t[:, :, ::2] | t[:, :, 1::2] << 4).tobytes()


def drawing(rgba, dark, before):
    """One picture -> its data, how it will look over the field, colours for the next."""
    c, a = rgba[..., :3], rgba[..., 3:]
    field = FIELD * (1 - max(0, dark) / 16)
    want = c + (1 - a) * field
    light = np.clip(want - field, 0, 1)
    wrong = 0                                   # by light alone, over what is brightest and bluest in the field
    for below in np.array(((0.9, 0.9, 0.9), (0.2, 0.5, 1.0))) * (1 - max(0, dark) / 16):
        wrong = np.maximum(wrong, np.abs(np.minimum(below + light, 1) - (c + (1 - a) * below)).max(-1))
    solid = (a[..., 0] > 0.45) & (wrong > 0.18) | (a[..., 0] > 0.85) & (wrong > 0.07)
    near = sum(np.roll(solid, s, (0, 1)) for s in ((0, 1), (1, 0), (0, -1), (-1, 0)))
    solid = (solid & (near > 0)) | (near == 4)
    light = light * ~solid[..., None]
    light[light.max(-1) < 0.05] = 0
    # Both layers, sharp and at half the size.
    half_light = grow(shrink(light))
    count = grow(shrink(solid.astype(float)))
    half_solid = count >= 0.5
    half_want = grow(shrink(want * solid[..., None])) / np.maximum(count, 0.25)[..., None]
    none = lambda layer: (layer ** 2).sum(-1)
    away = lambda x: ((want - field) * x[..., None] ** 1)
    layers = []
    layers.append((blocks(none(light)), blocks(none(light - half_light)), blocks(light.max(-1) > 0) > 0))
    hidden = np.where(solid[..., None], want - field, 0)
    half_hidden = np.where(half_solid[..., None], half_want - field, 0)
    layers.append((blocks(none(hidden)), blocks(none(hidden - half_hidden)), blocks(solid) > 3))
    state = [np.where(l[2] & (l[0] > (0.12 if i == 0 else 0.0)), 1, 0) for i, l in enumerate(layers)]           # 0 not there, 1 half, 2 sharp
    gain = sorted(((float(layers[i][1][y, x]) * (1.6 if i else 1), i, y, x) for i in (0, 1) for y, x in zip(*np.nonzero(state[i]))), reverse=True)
    tiles = sum(int((s > 0).sum()) for s in state)
    if tiles > TILES:                           # more than there is room for: the faintest go
        faint = sorted((float(layers[i][0][y, x]), i, y, x) for i in (0, 1) for y, x in zip(*np.nonzero(state[i])))
        for _, i, y, x in faint[:tiles - TILES]: state[i][y, x] = 0
        tiles = TILES
    for g, i, y, x in gain:
        if g < 0.06 or tiles + 3 > TILES: continue
        if state[i][y, x] == 1: state[i][y, x] = 2; tiles += 3
    # Colours.
    bits = np.zeros((2, 16), "u2")
    maps = {}
    seen = np.broadcast_to(field, want.shape).copy()
    after = []
    h, w = light.shape[:2]
    pattern = np.tile(BAYER, (h // 4, w // 4))[..., None]
    for i, (sharp, half, there, half_there) in enumerate(((light, half_light, light.max(-1) > 0, half_light.max(-1) > 0.03), (want, half_want, solid, half_solid))):
        use = [grow(grow(grow(grow(state[i] == k)))) for k in (1, 2)]
        pix = np.concatenate([half[use[0] & half_there], sharp[use[1] & there]])
        old = before[i] if before else None
        centre = colours_for(np.clip(pix, 0, 1), np.full(len(pix), 1.0), old)
        order = np.argsort(centre.sum(1), kind="stable") if old is None else np.arange(15)
        centre = centre[order]
        after.append(centre)
        five = np.rint(np.clip(centre, 0, 1) * 31).astype(int)
        bits[i, 1:] = five[:, 0] | five[:, 1] << 5 | five[:, 2] << 10
        look = np.vstack([np.zeros(3), five / 31]) if i == 0 else five / 31
        for k, (layer, mask) in enumerate(((shrink(half) if True else 0, shrink(half_there.astype(float)) > 0.5), (sharp, there))):
            p = layer + (pattern[:layer.shape[0], :layer.shape[1]] * (0.05 if i == 0 else 0.03))
            d = ((p[:, :, None] - look[None, None]) ** 2).sum(-1).argmin(-1) + (i == 1)
            maps[i, k + 1] = np.where(mask, d, 0)
            shown = np.where(mask[..., None], np.vstack([np.zeros(3), five / 31])[maps[i, k + 1]], 0)
            on = maps[i, k + 1] > 0
            if k == 0: shown, on = grow(shown), grow(on)
            at = use[k] & on
            seen[at] = np.minimum((seen if i == 0 else np.zeros_like(seen))[at] + shown[at], 1)
    # Sprites, the big ones first: a tile number's block of 16 is never crossed. Solid ones come first of all in the list: they are in front.
    parts = []
    for i in (1, 0):
        s = state[i].copy()
        for y in range(0, s.shape[0] - 1, 2):
            for x in range(0, s.shape[1] - 1, 2):
                k = s[y, x]
                if k and (s[y:y + 2, x:x + 2] == k).all(): parts.append((16 if k == 2 else 4, i, k, 1, y, x)); s[y:y + 2, x:x + 2] = 0
        for y, x in zip(*np.nonzero(s)): parts.append((4 if s[y, x] == 2 else 1, i, s[y, x], 0, y, x))
    if len(parts) > SPRITES:
        parts.sort(key=lambda p: -float(sum(layers[p[1]][0][p[4]:p[4] + 1 + p[3], p[5]:p[5] + 1 + p[3]].flat)))
        parts = parts[:SPRITES]
    parts.sort(key=lambda p: -p[0])
    data, listed = [], []
    for n, i, k, big, y, x in parts:
        unit = (8 if k == 1 else 16)
        size = unit * (1 + big)
        data.append(as_tiles(maps[i, k][y * unit:y * unit + size, x * unit:x * unit + size]))
        listed.append((i == 0, int(x) | int(y) << 4 | i << 8 | (k == 1) << 9 | big << 10 | sum(len(d) for d in data[:-1]) // 32 << 16))
    listed.sort(key=lambda s: s[0])
    data = b"".join(data)
    out = struct.pack("<2H", len(listed), len(data) // 32) + bits.tobytes() + b"".join(struct.pack("<I", int(s[1])) for s in listed) + data
    return out, seen, after


def film(job):
    path, aimed, length, sheet = job
    size = 256 if aimed == 1 else 160
    raw = np.fromfile(path, "f4")
    wash, pictures, at = [], [], 0
    for t in range(length):
        wash.append(raw[at:at + 2]); at += 2
        if t % 2: pictures.append(raw[at:at + 256 * size * 4].reshape(size, 256, 4)); at += 256 * size * 4
    light = light_of(wash, length)
    out, before, drawings, looks, worst = [], None, len(pictures), [], []
    for d, p in enumerate(pictures):
        data, seen, before = drawing(p, light[2 * d], before)
        out.append(data)
        if sheet and d % 4 == 1:
            field = FIELD * (1 - max(0, light[2 * d]) / 16)
            looks.append(np.vstack([seen, np.clip(p[..., :3] + (1 - p[..., 3:]) * field, 0, 1)]))
    chunks = max((struct.unpack_from("<H", d, 2)[0] + 15) // 16 for d in out)
    head = struct.pack("<H2B", length, drawings, chunks) + light.tobytes()
    at = len(head) + 4 * drawings
    places = []
    for data in out: places.append(at); at += len(data)
    if sheet:
        from PIL import Image
        Image.fromarray((np.hstack(looks) * 255).astype("u1")).save(sheet)
    return head + struct.pack(f"<{drawings}I", *places) + b"".join(out)


def sound(path):
    x = np.fromfile(path, "f4").astype(float)
    assert abs(x).max() < 4, f"{path}: this sound runs away"
    n = int(len(x) * RATE / 65536) // 16 * 16
    tones = np.fft.rfft(x)[:n // 2 + 1]         # everything our rate can carry
    x = np.fft.irfft(tones, n) * n / len(x)
    x *= 60
    loud = np.sqrt(np.convolve(x ** 2, np.ones(3000) / 3000, "same")).max()
    x *= np.clip(30 / max(loud, 1e-6), 0.5, 3)
    return np.rint(110 * np.tanh(x / 110)).astype("i1").tobytes()


def main():
    sheets = pathlib.Path(sys.argv[2]) if len(sys.argv) > 2 else None
    if sheets: sheets.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as folder:
        render(folder)
        entries = [(int(a), int(b, 16), int(c, 16), int(d), int(e), int(f)) for a, b, c, d, e, f in (l.split() for l in open(folder + "/list.txt"))]
        jobs, same = {}, {}
        for n, _, _, aimed, sided, length in entries:
            for side in range(1 + sided):
                path = f"{folder}/{n}-{side}.rgba"
                key = hash(open(path, "rb").read())
                same[n, side] = key
                jobs.setdefault(key, (path, aimed, length, sheets and str(sheets / f"{n}-{side}.png")))
        with ProcessPoolExecutor(4) as pool: films = dict(zip(jobs, pool.map(film, jobs.values())))
        out = bytearray(24 * (len(entries) + 1))
        places = {}
        def put(data):
            if data not in places:
                while len(out) % 4: out.append(0)
                places[data] = len(out); out.extend(data)
            return places[data]
        for k, (n, routine, card, aimed, sided, _) in enumerate(entries):
            you, other = put(films[same[n, 0]]), put(films[same[n, sided]])
            s = sound(f"{folder}/{n}.f32")
            at = put(s)
            struct.pack_into("<I2H4I", out, 24 * k, routine, card, aimed, you, other, at, at + len(s))
    pathlib.Path(sys.argv[1]).write_bytes(lzma.compress(bytes(out), preset=9) if sys.argv[1].endswith(".xz") else out)
    print(f"{len(films)} films, {len(out) >> 10} KB")


if __name__ == "__main__": main()
