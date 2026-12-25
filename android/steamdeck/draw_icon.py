"""Draws icon.png, the phone app's icon (app/src/main/res/mipmap-anydpi/ic_launcher.xml) at 256x256."""
from pathlib import Path
from PIL import Image, ImageDraw

K = 1024 / 108
im = Image.new("RGBA", (1024, 1024))
d = ImageDraw.Draw(im)
box = lambda x, y, w, h, r, c: d.rounded_rectangle([x * K, y * K, (x + w) * K, (y + h) * K], r * K, c)
box(4, 4, 100, 100, 18, "#1B1430")
box(28, 20, 52, 68, 4, "#E0B354")
box(34, 28, 40, 36, 0, "#3A2A66")
star = [(54, 31), (57.5, 41.5), (68.5, 41.5), (59.6, 48), (63, 58.5), (54, 52), (45, 58.5), (48.4, 48), (39.5, 41.5), (50.5, 41.5)]
d.polygon([(x * K, y * K) for x, y in star], "#FFE9A8")
box(34, 69, 40, 3, 0, "#8A6420")
box(34, 75, 28, 3, 0, "#8A6420")
im.resize((256, 256), Image.LANCZOS).save(Path(__file__).parent / "icon.png")
