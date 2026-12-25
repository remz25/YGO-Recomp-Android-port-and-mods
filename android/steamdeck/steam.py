"""The game in the player's Steam library (called by AppRun):

    steam.py listed APP         0 if a library entry starts APP
    steam.py pictures ART       puts ART/* on every entry of this game that has no picture of that kind yet

Reads Steam's shortcuts.vdf and only ever adds files to its grid folder; nothing there is replaced or changed.
"""
import shutil, sys, zlib
from pathlib import Path

KINDS = {"cover.jpg": "p", "wide.jpg": "", "hero.jpg": "_hero", "logo.png": "_logo", "icon.png": "_icon"}


def read(data, at=0):
    """One level of a binary VDF -> its values, and where it ends."""
    out = {}
    while at < len(data) and data[at] != 8:
        kind, end = data[at], data.index(0, at + 1)
        key, at = data[at + 1:end].decode("utf-8", "replace").lower(), end + 1
        if kind == 0:
            out[key], at = read(data, at)
        elif kind == 1:
            end = data.index(0, at)
            out[key], at = data[at:end].decode("utf-8", "surrogateescape"), end + 1
        elif kind == 2:
            out[key], at = int.from_bytes(data[at:at + 4], "little"), at + 4
        else:
            raise ValueError(f"kind {kind} at {at}")
    return out, at + 1


def entries():
    seen = set()
    for home in (".local/share/Steam", ".steam/steam", ".steam/root", ".var/app/com.valvesoftware.Steam/.local/share/Steam"):
        for file in (Path.home() / home / "userdata").glob("*/config/shortcuts.vdf"):
            if file.resolve() in seen:
                continue
            seen.add(file.resolve())
            try:
                games = read(file.read_bytes())[0].get("shortcuts", {})
            except (ValueError, OSError) as error:
                print(f"{file}: {error}", file=sys.stderr)
                continue
            for game in games.values():
                exe, name = game.get("exe", ""), game.get("appname", "")
                number = game.get("appid") or zlib.crc32((exe + name).encode("utf-8", "surrogateescape")) | 0x80000000
                if "wct2004" in (exe + game.get("launchoptions", "")).lower():
                    yield file.parent / "grid", number, exe


def main():
    if sys.argv[1] == "listed":
        sys.exit(not any(exe.strip('"') == sys.argv[2] for _, _, exe in entries()))
    for grid, number, exe in entries():
        grid.mkdir(exist_ok=True)
        for name, kind in KINDS.items():
            if not any((grid / f"{number}{kind}{end}").exists() for end in (".png", ".jpg", ".jpeg", ".webp")):
                shutil.copyfile(Path(sys.argv[2]) / name, grid / f"{number}{kind}{Path(name).suffix}")
                print(f"picture {name} for {exe}", file=sys.stderr)


if __name__ == "__main__":
    main()
