"""Turns fields.toml and fields/*.png into fields.h for custom.c. Called by build.sh."""
import struct
import tomllib
from pathlib import Path

from PIL import Image

HERE = Path(__file__).parent
bgr = lambda c: c[0] >> 3 | c[1] >> 3 << 5 | c[2] >> 3 << 10
# The mat's own colours (0x086A6640). Only the greys take the tint; letters and digits stay legible.
MAT = (0x7C1F, 0x0000, 0x14A5, 0x3927, 0x392A, 0x41A9, 0x41EF, 0x4E2D, 0xD672, 0xDA75, 0x6318, 0x6B59, 0xFFFF, 0x83E0, 0x035F, 0x83FF)


def tinted(colour):
    tint = bytes.fromhex(colour)
    out = []
    for c in MAT:
        r, g, b = (c & 31) * 8, (c >> 5 & 31) * 8, (c >> 10 & 31) * 8
        light = (r + g + b) / 765
        out.append(c if max(r, g, b) - min(r, g, b) > 90 else bgr([min(255, int(t * light)) for t in tint]))
    return out


def picture(path):
    """As the game keeps them: size, palette, size, 16 tiles, 16 places."""
    image = Image.open(path).convert("RGB")
    colours = [c for _, c in image.getcolors(1024)]
    if image.size != (32, 32) or len(colours) > 15:
        raise SystemExit(f"{path}: must be 32x32 with up to 15 colours")
    colours.sort(key=sum)
    data = [16] * 4 + [0] + [bgr(c) for c in colours] + [0] * (15 - len(colours)) + [16] * 4
    for tile in range(16):
        for y in range(8):
            row = [colours.index(image.getpixel((tile % 4 * 8 + x, tile // 4 * 8 + y))) + 1 for x in range(8)]
            data += [sum(p << 4 * i for i, p in enumerate(row[k:k + 4])) for k in (0, 4)]
    data += [16, 16, 16, 0]
    for tile in range(16):
        data += [tile // 4 << 8 | tile % 4, tile]
    assert len(data) * 2 == 632
    return data


def main():
    fields = tomllib.loads((HERE / "fields.toml").read_text("utf-8"))["field"]
    out = ["// Made by fields.py from fields.toml.",
           "typedef struct { const char *name, *how; const void *picture; const u16 *mat; u8 champion, first[2], last[2]; } Field;"]
    array = lambda name, data: out.append(f"static const u16 {name}[] = {{{','.join(map(hex, data))}}};")
    rows = []
    for i, f in enumerate(fields):
        if len(f["name"]) > 24 or len(f.get("how", "")) > 38:
            raise SystemExit(f"fields.toml: {f['name']}: too long")
        if isinstance(f["picture"], str):
            array(f"picture_{i}", picture(HERE / "fields" / (f["picture"] + ".png")))
            shown = f"picture_{i}"
        else:
            shown = f"(const void *){ORIGINAL[f['picture']]:#x}"
        if "mat" in f:
            array(f"mat_{i}", tinted(f["mat"]))
        after = (f.get("after", []) + [[0, 0], [0, 0]])[:2]
        rows.append(f'{{ "{f["name"]}", "{f.get("how", "")}", {shown}, {f"mat_{i}" if "mat" in f else 0}, {int(f.get("champion", False))}, '
                    f'{{{after[0][0]},{after[1][0]}}}, {{{after[0][1]},{after[1][1]}}} }}')
    out.append("static const Field fields[] = {\n    " + ",\n    ".join(rows) + "\n};")
    (HERE / "fields.h").write_text("\n".join(out) + "\n")


ORIGINAL = (0x86A7660, 0x86A78D8, 0x86A7B50, 0x86A7C08, 0x86A7D7E, 0x86A7FF6, 0x86A826E)
if __name__ == "__main__":
    main()
