# Boss music

The themes of Yugi, Kaiba and Bakura from *Yu-Gi-Oh! Worldwide Edition - Stairway to the Destined Duel*, in place of this game's duel music. State: 0.20.0.

| Theme | Always | Only as a boss (Shadow Encounters) or in the Duelist Cup |
|---|---|---|
| Yugi | Yugi, Yami Yugi | Joey, Mai, Mako |
| Kaiba | Kaiba | Pegasus, Ishizu |
| Bakura | Bakura, Yami Bakura | Yami Marik, Rare Hunter, Weevil |

Everything else keeps the game's music: other opponents, menus, the end of a duel. Sound effects are untouched. Menu, "Boss music": *Themes* or *Original*, at once and in the running duel too.

## The music file

The music belongs to the other game. It is **not** in this repository, the APK or the AppImage; `.gitignore` keeps `*.wctmusic` out. Each player makes the file from their own ROM
(American, 16 MB, SHA-1 `53d4ae06…55c0`), once:

    python3 music/make_boss_music.py worldwide_edition.gba boss-music.wctmusic

- **Phone:** open or share the file and choose *Add boss music*; or hold the app's icon and choose *Add boss music*, then pick the file. It is checked and copied to `files/music`.
- **Steam Deck:** put it into Downloads before the app starts. It is copied to `~/Games/WCT2004/music`. To replace it later, delete it there first.

Without the file, or with a damaged one, nothing changes. After adding it, it is taken up with the next duel.

## How it works

- `make_boss_music.py` runs the ROM in mGBA and asks the game's sound driver (variables at 0x03005110) for songs 15, 9 and 14. The game picks them through its tables at 0x081742E8 (character) and
  0x08231138 (song). Their second round is cut out (92.7, 85.6 and 61.7 s, 32768 Hz mono) and packed as IMA ADPCM, 3.9 MB with a CRC.
- `native/boss_music.cpp` looks once per emulated frame (not per drawn picture: the engine skips those, for one while its menu is open) at this game's driver (0x03005390): plays (+0x31C), song (+0x322; 1-6 are the duel songs), music volume (+0x331). While a theme is due it holds the
  volume at 0, which silences only the music, and plays the theme through the engine's audio stream. Fading out by the game, another song or the setting fades the theme out.
- The mode's main loop (0x03000290) lies in 0x08DA0000-0x08DA7FFF for boss duels and the Cup; that tells them from the campaign.
- Nothing in the save or in the card patch changes. A snapshot can hold the volume 0; the game's driver then raises it again by itself (tested with the setting on *Original* and without this module).
- The engine opens its stream only while a mod package's plugin starts. The host code opens that window itself (`begin_stream_activation`); a package would have changed the identity of all snapshots.

## Tests

`python3 music/test_boss_music.py game.gba saved_game.sav boss-music.wctmusic ../../gbarecomp`: this module and the engine's mixer on the patched game in mGBA.

| Test | Result |
|---|---|
| Opponents 1-28 in the campaign, in a boss duel, in the Duelist Cup | PASS (opponent and mode written into a running duel) |
| No file; damaged file | PASS: the game's music |
| The themes are the right ones, compared with recordings of duels in Worldwide Edition | PASS |
| Loudness | PASS: 2590 against 2925 of the game's music (Bakura) |
| Goes on after a round | PASS |
| Switched off and on in the duel; snapshot loaded; fade at the end; the jingle after it | PASS |
| Sound effects with the volume held at 0 | PASS |
| The app itself, a campaign duel, its sound recorded | PASS: Yugi has his theme and nothing else, Tea the game's music |
| Steam Deck: file found in Downloads and copied | PASS |
| Android: APK holds the screen and the shortcut; its check takes the file and refuses a damaged one and a ROM | PASS (check run outside a phone) |
| Android: adding the file on a phone; how it sounds on a phone or a Deck | NOT TESTED |
