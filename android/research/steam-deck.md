# Steam Deck

One AppImage (`steamdeck/build.sh` → `dist/WCT2004-<version>-SteamDeck.AppImage`) with the program, SDL and the card patch of the
Android app. It holds no ROM. Same code as on the phone: `native/`, with the parts for the Deck behind the variable `WCT2004_FOLDER`.

## Use

1. In Desktop Mode put the AppImage and your ROM (`.gba`, or a `.zip` with it) into Downloads.
2. Right-click the AppImage → Properties → Permissions → *Is executable*.
3. Double-click it once: it finds the ROM and copies it. To take the phone's save along, export it in the phone app, put
   `wct2004.sav` into Downloads *before* this first start, and answer *Yes*.
4. Answer *Yes* to *Add the game to Steam*. It is then in Game Mode under Non-Steam, with its name and pictures.

| Deck | Game |
|---|---|
| D-pad or left stick, A, B, L1, R1 | the same |
| Menu ☰ / View ⧉ | Start / Select |
| R2 held; Y | fast forward; on or off ([emulator-controls.md](emulator-controls.md)) |
| L2 held | rewind |
| View + R1 / L1 | save / load a state |
| Click a stick (L3, R3) | the app's menu: game speed, effects, card pictures, Quit game |

Everything of the player's is in `~/Games/WCT2004`: `roms`, `saves/wct2004.sav`, `music` ([boss-music.md](boss-music.md)), settings, `log.txt`. A new version of the app takes the
old one's place and uses the same folder; an existing save is never overwritten. The phone and the Deck do not exchange saves by themselves.

Leaving through Steam, closing the window and a crash all lead back to the last snapshot (a new one every 30 seconds of play); *Quit game* in the menu ends for good.

## In the Steam library

`AppRun` copies the app to `~/Games/WCT2004/WCT2004.AppImage`, so that the entry stays valid: a newer AppImage replaces that copy when it is started once from anywhere, an older one does not.
It writes `~/.local/share/applications/wct2004.desktop` and hands it to SteamOS's `steamos-add-to-steam`. Then `steam.py` finds the entry's number in Steam's `shortcuts.vdf` and puts the
pictures of `steamdeck/art` into the `grid` folder beside it, also for an entry the player made by hand (at every start). A picture that is there already stays. It asks once; not in Game Mode.
Steam shows new pictures after it has been restarted, also by going to Game Mode.

`steamdeck/draw_art.py` draws the pictures from the originals of our own card art, with the font Cinzel (OFL). Nothing in them is from the game.

| Test (Steam and its tool replaced by a stand-in) | Result |
|---|---|
| First start with ROM and music in Downloads: asked, copied, entry, five pictures | PASS |
| Second start; declined and not asked again; a chosen picture stays, a missing one comes back | PASS |
| Newer version replaces the copy, older one does not; damaged `shortcuts.vdf` | PASS |
| The real Steam and `steamos-add-to-steam` | NOT TESTED |

## Tests

In the build container (Ubuntu 24.04, no graphics card), European ROM, version 0.19.0.

| Test | Result |
|---|---|
| ROM found in Downloads: `.zip`, odd file names, damaged archives beside it | PASS |
| No ROM: explanation, then a file window; a wrong file is refused; the window closed | PASS (stand-in for the dialog program) |
| Phone save offered and taken only while there is none; second start asks nothing; save and own patches stay | PASS |
| Full screen at 1280×800: picture 1200×800, exactly five times the original | PASS with a window manager, picture cut off without one |
| Controller (virtual): game, duel, the app's menu, also with the mouse pointer lying over it | PASS |
| New cards, campaign with a 0.19.0 save | PASS |
| Stopped from outside, window closed, killed: goes on at the snapshot; Quit game: title screen | PASS |
| Second copy started meanwhile | PASS (ends at once) |
| Android app still builds from the shared code | PASS |
| Needs glibc 2.38 or newer: SteamOS 3.6 on | from the symbols, NOT TESTED on SteamOS |
| Speed | NOT TESTED: software drawing here is too slow for full speed at 1280×800. The game's own thread needs about 7 ms of the 16.7 per frame |
| A real Deck: Game Mode, Steam Input, sound, touch, sleep, *Add to Steam*, the ROM window in Game Mode | NOT TESTED |
| American ROM | NOT TESTED on this build |
