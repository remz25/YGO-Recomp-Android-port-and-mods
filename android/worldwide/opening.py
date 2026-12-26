#!/usr/bin/env python3
"""The opening: the thanks to Kazuki Takahashi and the title, from the two supplied pictures to what the ROM holds.

    python3 worldwide/opening.py tribute.png title.png      makes worldwide/opening/*.png anew (needs scipy); make_wwe.py only reads those

Both pictures are 1671x941. They are made smaller by one factor in both directions (nothing is stretched), 240x139 of 247x139 are kept, and
a dark bar fills the rest of the 160 lines. Taken out: only writing that is written anew, larger or in other words.
Colour 0 is black, 1-239 are the picture's; those from 240 are the letters that light up and go dark (hack/opening.c).
"""
import os, struct, sys
from PIL import Image, ImageChops

HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "opening")
PAGES = ("tribute", "title", "menu")
AT = 0x1A00000                                                      # in the ROM; hack/opening.c has the same address
INK, INK2 = 240, 244                                                # four shades each, faint to full: the prompt or the left word; the right word
SCALE, ROWS = .148, 139


def pack(b):
    """LZ77 as the GBA's own routine unpacks it into video memory (no copy from one byte back)."""
    out, i, where = bytearray(struct.pack("<I", len(b) << 8 | 0x10)), 0, {}
    while i < len(b):
        flags, at = 0, len(out); out.append(0)
        for bit in range(8):
            if i >= len(b): break
            best = (0, 0)
            for p in reversed(where.get(b[i:i + 3], ())[-64:]):
                if i - p > 4096: break
                if i - p < 2: continue
                n = 3
                while n < 18 and i + n < len(b) and b[p + n] == b[i + n]: n += 1
                if n > best[0]: best = n, i - p
                if n == 18: break
            n = best[0] if best[0] > 2 else 1
            if n > 2: flags |= 0x80 >> bit; out += struct.pack(">H", n - 3 << 12 | best[1] - 1)
            else: out.append(b[i])
            for k in range(i, i + n): where.setdefault(b[k:k + 3], []).append(k)
            i += n
        out[at] = flags
    return bytes(out) + b"\0" * (-len(out) % 4)


def data():
    """What lies at AT: three times palette and picture (addresses), then the data."""
    head, body = b"", b""
    for n in PAGES:
        im = Image.open(os.path.join(HERE, n + ".png")); assert im.size == (240, 160) and im.mode == "P", n
        p = (im.getpalette() + [0] * 768)[:768]
        colours = struct.pack("<256H", *(p[i] >> 3 | p[i + 1] >> 3 << 5 | p[i + 2] >> 3 << 10 for i in range(0, 768, 3)))
        for b in (colours, pack(im.tobytes())): head += struct.pack("<I", 0x8000000 + AT + 8 * len(PAGES) + len(body)); body += b
    return head + body


def convert(tribute, title):
    import numpy as np
    from PIL import ImageDraw, ImageFilter, ImageFont
    from scipy.ndimage import binary_dilation, gaussian_filter
    font = lambda name, size: ImageFont.truetype({"serif": "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf", "sans": "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"}[name], size)
    def small(a):
        im = Image.fromarray(a.clip(0, 255).astype("uint8")).resize((round(1671 * SCALE), ROWS), Image.LANCZOS).filter(ImageFilter.UnsharpMask(.6, 60, 0)); x = im.width - 240 >> 1
        out = Image.new("RGB", (240, 160)); out.paste(im.crop((x, 0, x + 240, ROWS))); return out
    def bar(im, ROWS=ROWS):                                                    # the lines the wide pictures leave free
        for y in range(ROWS - 4, 160): ImageDraw.Draw(im).line((0, y, 239, y), fill=(255, 214, 120) if y == ROWS - 3 else (150, 92, 30) if y in (ROWS - 4, ROWS - 2) else (20 - (y - ROWS) // 3, 6, 40 - (y - ROWS)))
    def plate(im, x0, y0, x1, y1):                                  # as in the pictures: black with pointed ends and a violet edge
        m = (y0 + y1) / 2; w = (y1 - y0) / 2
        big = Image.new("L", (960, 640)); d = ImageDraw.Draw(big)
        shape = lambda e: [(4 * a, 4 * b) for a, b in ((x0 - e, m), (x0 + w - e / 2, y0 - e), (x1 - w + e / 2, y0 - e), (x1 + e, m), (x1 - w + e / 2, y1 + e), (x0 + w - e / 2, y1 + e))]
        for e, c in ((2.6, (90, 20, 150)), (1.5, (236, 170, 255)), (.2, (10, 4, 22))): big.paste(0, (0, 0, 960, 640)); d.polygon(shape(e), fill=255); im.paste(c, mask=big.resize((240, 160), Image.LANCZOS))
    def words(t, f):                                                # -> mask, antialiased
        m = Image.new("L", (240, 24)); ImageDraw.Draw(m).text((2, 4), t, font=f, fill=255); b = m.getbbox(); return m.crop((b[0], 0, b[2], 24))
    letters = {}
    def light(page, t, x, y, ink, size=8):                          # letters with a colour of their own, 1 bit
        m = words(t, font("sans", size)); m = m.crop(m.getbbox())
        letters.setdefault(page, []).append((m, x - m.width // 2, y - m.height // 2, ink))
    def arrow(page, x, y, way, ink):
        m = Image.new("L", (4, 7)); [m.putpixel((i if way > 0 else 3 - i, j), 255) for i in range(4) for j in range(7) if abs(j - 3) <= 3 - i]; letters.setdefault(page, []).append((m, x - 2, y - 3, ink))

    # ---- the thanks ----
    a = np.array(Image.open(tribute).convert("RGB")).astype(float); assert a.shape == (941, 1671, 3)
    keep = a.copy()
    y0, y1, x0, x1 = 296, 900, 455, 1300                             # the old writing: found by its brightness, filled from around it
    part = a[y0:y1, x0:x1]; yy, xx = np.mgrid[y0:y1, x0:x1]
    old = (part.min(2) > 70) | ((part[..., 0] > 120) & (part[..., 1] > 70) & (yy < 640) & (xx > 500))
    old &= (xx > 474 + np.clip(yy - 520, 0, None) * .62) & (xx < 1290 - np.clip(yy - 420, 0, None) * .85) | (yy > 795) & (xx > 595) & (xx < 1075) & (yy < 890)
    old |= (yy > 540) & (yy < 648) & (xx > 520) & (xx < 1150 - np.clip(yy - 560, 0, None) * .4) & (part.max(2) > 60) | (yy > 800) & (yy < 890) & (xx > 598) & (xx < 1072)
    old = binary_dilation(old, iterations=9); good = (~old).astype(float); fill, need = np.zeros_like(part), np.ones(old.shape, bool) & old
    for s in (6, 12, 25, 50, 100):
        w = gaussian_filter(good, s); f = np.stack([gaussian_filter(part[..., k] * good, s) for k in range(3)], 2) / np.maximum(w, 1e-6)[..., None]; now = need & (w > .06); fill[now] = f[now]; need &= ~now
    part[old] = np.stack([gaussian_filter(np.where(old, fill[..., k], part[..., k]), 3) for k in range(3)], 2)[old]
    im = small(a); bar(im, 142)
    f = font("serif", 9); gap = lambda t: f.getlength(t)
    text = ["First, I want to say thank you to Kazuki Takahashi. Yu-Gi-Oh! has been a part of my life a lot of my childhood and even made its way into my adulthood.",
            "I made a lot of friends thanks to this game and I just wanted to say thank you."]
    lines, y = [], 44
    for t, wide in zip(text, (138, 120)):
        line = ""
        for w in t.split():
            if gap(line + " " + w) > wide: lines.append((y, line)); y += 9; line = w
            else: line = (line + " " + w).strip()
        lines.append((y, line)); y += 13
    ink = Image.new("L", (240, 160))
    for y, t in lines:
        m = words(t, f); one = Image.new("L", (240, 160)); one.paste(m, (132 + (y > 88) * 12 - m.width // 2, y - 5)); ink = ImageChops.lighter(ink, one)
    end = lines[-1][0] + 13
    gold = words("Now on to Battle City.", font("serif", 10)); goldink = Image.new("L", (240, 160)); goldink.paste(gold, (144 - gold.width // 2, end - 5))
    sign = keep[645:745, 632:1052].min(2); sign = gaussian_filter(sign, 1.2); sign = Image.fromarray(((sign - 70).clip(0, 110) * 255 / 110).astype("uint8")).resize((80, 19), Image.LANCZOS)     # the signature of the picture, a little larger than the rest
    signink = Image.new("L", (240, 160)); signink.paste(sign.point(lambda v: min(255, int(v * 1.5))), (54, 141))
    around = np.maximum.reduce([np.array(i).astype(float) for i in (ink, goldink)])
    shade = np.clip(gaussian_filter(around, 3.2) / 255 * 5, 0, .88)[..., None]; im = Image.fromarray((np.array(im) * (1 - shade) + np.array([12, 4, 28]) * shade).astype("uint8"))
    strong = lambda i: i.point(lambda v: min(255, int(v * 1.35)))
    im.paste((255, 255, 255), mask=strong(ink)); im.paste((255, 206, 104), mask=strong(goldink)); im.paste((255, 255, 255), mask=signink)
    plate(im, 152, 145, 228, 156); print("lines", lines, "end", end)
    ring = Image.new("L", (44, 44)); ImageDraw.Draw(ring).ellipse((1, 1, 42, 42), outline=255, width=4); ring = ring.resize((11, 11), Image.LANCZOS)
    letters["tribute"] = [(ring, 160, 145, INK)]; light("tribute", "A", 166, 150, INK, 7); light("tribute", "Continue", 197, 151, INK)
    pages = {"tribute": im}

    # ---- the title ----
    a = np.array(Image.open(title).convert("RGB")).astype(float); assert a.shape == (941, 1671, 3)
    for y in range(822, 872): a[y, 440:1235] = a[821, 440:1235] * (872 - y) / 51 + a[872, 440:1235] * (y - 821) / 51        # the small line of writing
    clean = small(a); bar(clean)
    for page in ("title", "menu"):
        im = clean.copy()
        if page == "title": plate(im, 70, 106, 170, 121)
        else: plate(im, 40, 106, 200, 121)
        t = words("AN EXPANDED BATTLE CITY EXPERIENCE" if page == "title" else "\u00a91996 KAZUKI TAKAHASHI", font("sans", 8)); im.paste((214, 196, 236), (120 - t.width // 2, 144 - 1), t); pages[page] = im
    light("title", "PRESS START", 120, 114, INK, 9)
    light("menu", "NEW GAME", 84, 114, INK); light("menu", "CONTINUE", 158, 114, INK2); arrow("menu", 54, 114, 1, INK); arrow("menu", 127, 114, 1, INK2)
    os.makedirs(HERE, exist_ok=True)
    for page, im in pages.items():
        five = Image.fromarray(np.array(im) >> 3 << 3); q = five.quantize(239, Image.Quantize.MEDIANCUT, kmeans=3)
        p = q.getpalette()[:717]; p += [0] * (717 - len(p)); body = np.array(q) + 1; full = [0, 0, 0] + p + [70, 66, 80, 130, 128, 140, 190, 190, 200, 255, 255, 255] * 2 + [0] * 24
        for m, x, y, c in letters[page]: k = (np.array(m).astype(int) * 4 + 100) // 255; body[y:y + k.shape[0], x:x + k.shape[1]][k > 0] = c + k[k > 0].clip(1, 4) - 1
        out = Image.fromarray(body.astype("uint8"), "P"); out.putpalette(full); out.save(os.path.join(HERE, page + ".png"), optimize=True)
    print({n: len(pack(Image.open(os.path.join(HERE, n + ".png")).tobytes())) for n in PAGES})


if __name__ == "__main__":
    if len(sys.argv) != 3: sys.exit(__doc__)
    convert(*sys.argv[1:])
