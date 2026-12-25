# The game as a plain ROM for emulators

`gba/make_gba.py` makes one `.gba` from the player's own ROMs, for mGBA, RetroArch (EmuDeck) and others. All cards, effects, opponents and modes were always in the card patch; what the app
draws and plays from outside was missing there. Two of these things are now in the ROM itself (code: `gba/hack.c`, `gba/hack.s`):

| | App | ROM |
|---|---|---|
| Each card's picture on the small cards of a duel | yes, two sizes | yes, the full size |
| Boss music | yes, can be switched off | yes, with the ROM of Worldwide Edition; no switch |
| Raigeki's animation with its thunder | yes | yes; B ends it. No switch |
| The other card and duel animations, game speed, save snapshots | yes | no; the emulator has its own fast forward and states |

    python3 gba/make_gba.py wct2004_europe.gba out.gba [worldwide_edition.gba]

16 MB without the music, 32 MB with it. The result holds the games and stays with the owner of the ROMs: `.gitignore` keeps `*.gba` out. The save is the app's (`wct2004.sav`, 32 KB, named like
the ROM). The app does not use any of this and is unchanged.

## Where things are

| Address | What |
|---|---|
| 0x08DC0000 | `hack.bin`, with the table of its entries |
| 0x08DD0000 | start and end of the three themes; zeros without them |
| 0x08DD0020 | Raigeki: where its pictures and its sound are |
| 0x08E00000 | 1138 pictures of 236 bytes: 11 colours, how often each occurs, 16x25 pixels of 4 bits |
| 0x08E80000 | pictures (31 KB) and sound (23 KB) of Raigeki, made by `gba/effects.py` |
| 0x09000000 | the themes, 8 bits, 21024 Hz (the rate of the game's own driver) |
| 0x02032000 | our memory, below 32 KB. The game has no pointer above 0x02031334 and left 0x02031400-0x0203FFFF zero in three runs |

## Pictures

As `native/card_art.cpp`: the same places in video memory, seven free palettes on the field, unused rows for sprites, everything given back on other screens. Differences: the pictures are reduced
beforehand, and with more cards than palettes a picture takes over the closest palette there is.
The game loads its own sprite graphics over ours during a duel; every frame looks at two lines of each tile and puts ours back.

## Music

The game mixes 16 samples at a time in work memory (copied from 0x08099040). Its end now goes through `mix_hook`, which adds the theme to both sides, four samples at once; while fading, one by one.
The game's own music is held at volume 0, effects are untouched. Opponents and rules: [boss-music.md](boss-music.md). Like the game's mixer, ours does not limit the sum.

## Raigeki

As `native/card_effects.cpp`: the field darkens, a bolt strikes each monster of the other side from left to right, one white flash for all of them, rings and sparks. Its effect's routine
(0x08042CB0) answers "call me again" for 50 frames; then the game goes on and destroys the monsters itself.

- Ten drawings of a bolt, 32x192, all bolts show the same one, every second turned round. The sprites are of the kind that blends; with weight 16 for them and 16 less the darkness for what is
  below, their colours are light added to the picture. The rest of the screen is darkened or brightened by the hardware's brightness.
- 116 tiles and one palette row that no sprite uses are borrowed and given back. If there is no room, the effect happens without the animation.
- Light, tiles and colours are set first thing after a picture; the sprites are put into the list for the next one. The game's own upload takes too long for doing it after.
- The thunder goes into the mixer like the theme, but the sum is limited.

Save states: the mixer in work memory holds the address 0x08DC0100. It stays there, so states made from this version on can be loaded in later ones; states of the first ROM with music cannot.

## Tests

`python3 gba/test_gba.py out.gba saved_game.sav field.png`, in mGBA.

| Test | Result |
|---|---|
| Opponents 1-28 in the campaign, a boss duel, the Duelist Cup | PASS |
| What is heard is the right theme, equal on both sides, loudness 2490-2786 against 2889 of the game's music | PASS |
| Goes on after a round; fades out; the game's music comes back | PASS |
| Twenty different cards on the field, some sideways, seven in the hand, back from the card view | PASS, looked at |
| Raigeki against 1, 2 and 5 monsters; by the computer; negated; ended with B: the right monsters are destroyed, colours and blending are as before | PASS |
| The thunder comes with the first bolt, over the music too | PASS |
| The hand keeps its colours after "START DUEL" (first showed the letters' colours for six frames; now other colour rows are borrowed) | PASS |
| Raigeki when there is no room for its tiles | NOT TESTED |
| Decks of forty random cards, random buttons, 700 presses | PASS, looked at |
| New game, first duel, saved, "Continue" | PASS |
| Frames on the duel screen without a game step: three duels with random buttons | 12.7, 12.7, 11.3 % (with Raigeki in the ROM the same) against 10.5, 11.6, 11.4 % without pictures and music; the duels differ, so this is a rough comparison |
| Link duels; a real GBA with a flash cartridge; a Steam Deck; other emulators than mGBA | NOT TESTED |
