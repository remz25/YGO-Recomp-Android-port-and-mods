> **Looking for the GBA patch *Battle City Worldwide Edition*?** [Download and instructions](worldwide/download/README.md)

# WCT 2004 on Android

## Install
1. Copy the APK to the phone and open it. Allow "install unknown apps" when asked.
2. Open **WCT 2004 Recomp** and pick your own 16 MB `.gba` dump of Yu-Gi-Oh!
   World Championship Tournament 2004. Unzip it first. Accepted SHA-1s:
   - Europe: `97a2e7cf6613538216dc807ae5ed92eaa4b9d7a8` (tested)
   - USA: `3a7fceffa1405640fe4606e006d272d1af542f2b` (untested, no new cards yet)

   Anything else, including a pre-patched ROM, is refused.
3. The BIOS is optional; the engine has its own.
4. On-screen buttons appear in game. A three-finger tap opens the menu.

Needs Android 9 or later on a 64-bit ARM phone.

## Boss music

Themes from Worldwide Edition against Yugi, Kaiba, Bakura and the bosses, from a file each player makes from their own ROM: [research/boss-music.md](research/boss-music.md).

## Worldwide Edition

The Expanded Championship: Shadow Encounters, Grand Championship and Convergence Monsters for *Worldwide Edition* (USA), a GBA ROM made from your own: [research/worldwide-edition.md](research/worldwide-edition.md).

## Steam Deck

For GBA emulators: [research/gba-rom.md](research/gba-rom.md). Buttons, fast forward and rewind: [research/emulator-controls.md](research/emulator-controls.md). The same game as one AppImage, built with `steamdeck/build.sh`: [research/steam-deck.md](research/steam-deck.md).

## New cards
`cards/cards.toml` lists the new cards and `cards/art/` holds their pictures
(any size; shrunk to 72x80 and 64 colours). To change them:

    pip install pillow
    python3 cards/make_patch.py path/to/your_rom.gba

A card with an `effect` line also gets new game code from `cards/effects/`
(Arcane Suppression, Crimson Avenger, Abyssal Collector and Guardian of the
Last Light, Bone Mouse, Clown Zombie and Lord of the Skull Servants so far; status in [research/new-effects.md](research/new-effects.md)).
A card with a `materials` line is a Convergence Monster: it waits in the Fusion Deck
and is summoned by Tributing monsters of the right Attributes, without a Spell Card
(Crimson Flame Emperor and five more Convergence Sovereigns), or two of one Type
(twenty Level 10 bosses, `cards/bosses/`: [research/TYPE_CONVERGENCE_BOSSES.md](research/TYPE_CONVERGENCE_BOSSES.md)). Rules and how to add
more: [research/convergence.md](research/convergence.md). Tests:
[CONVERGENCE_TEST_REPORT.md](CONVERGENCE_TEST_REPORT.md).

Five cards support Ritual Summoning (Ritual Calling, Sacrificial Offering, Forbidden Ritual Recovery,
Graveyard Rebirth, Thousand-Eyes Offering; code in `cards/systems/ritual.s`). Pegasus plays them in the
Championship: [research/RITUAL_REAWAKENING_THOUSAND_EYES_REPORT.md](research/RITUAL_REAWAKENING_THOUSAND_EYES_REPORT.md).

`cards/balance.toml` holds new ATK and DEF for 474 of the game's own monsters (Levels 3 to 7)
and how strong a monster Sangan and the six recruiters can fetch. Reasons and further
proposals: [research/balance/](research/balance/). `cards/art/collection/` holds pictures for
15 more Convergence Monsters that are not in the game yet.
Save states only load with the card set they were made with; the game's own
save is not affected.

Then raise `payloadVersion` in `app/build.gradle` and rebuild. The game has a
fixed 1,138 card slots, so each new card replaces an old monster, everywhere it
appears: your deck, booster packs and opponents' decks. Only effect-free
monsters can be replaced; effects are tied to the slot in the game's code.
The game's sorted card lists still use the old cards' positions.

The result is `payload/mods/card-patches/BYWP/new-cards.ips`. Every `.ips` in
the folder for your ROM's game code (BYWP is Europe) is applied in memory at
launch, in name order; your ROM file is not changed. Two patches may not touch
the same bytes. Delete the file and rebuild to play without the new cards.

## Opponents

All 28 campaign opponents play complete decks around their theme ([cards/campaign_decks.toml](cards/campaign_decks.toml),
[lists and tests](research/opponent-decks/README.md)), and the computer plays better in its main phase
([research/stronger-computer.md](research/stronger-computer.md)).

**Convergence Championship** (Options > Championship & Customise): a tournament of eight with its own decks
([cards/championship.toml](cards/championship.toml), [research/convergence-championship.md](research/convergence-championship.md)).
Campaign records and unlocking stay separate from it.

## Deck recipes, duel fields and card backs

**Shadow Encounters**: after every fourth ordinary campaign victory a boss interrupts the campaign, with a deck, a place and a
Field Spell of their own. The first victory over each brings a Convergence Monster for certain; apart from the starter decks nothing else
gives them any more. Ten bosses so far. Beaten bosses can be fought again in Options > Championship & Customise. Everything about them
stands in [cards/shadow/shadow.toml](cards/shadow/shadow.toml); how it works: [research/shadow-encounters.md](research/shadow-encounters.md).

**Duelist Cup** (same menu): a knockout tournament against fifteen of the campaign's characters with their campaign decks; how it
works: [research/duelist-cup.md](research/duelist-cup.md).

Options > Championship & Customise has three more entries:

- **Deck Recipes:** 24 places for decks with a name of your own. Save a deck, load it into one of the game's
  three decks, look at its cards, rename, copy or delete it. To edit one, load it, change the deck in the game's
  editor and save it again. Before loading, the game lists cards that you lack or that the limitation list forbids;
  it asks before it replaces a deck, and nothing is ever swapped for another card. Each recipe is kept twice, so
  losing power while saving never costs the one before.
- **Duel Field:** the seven fields of the original game and eight new ones, opened by victories. The default is
  the original look, where the opponent's Level decides.
- **Card Back:** the pattern in seven other colours, opened by victories, for both players. The golden edge stays,
  because the cards' frames share its colours. The default is the original.

Recipes, field, card back and the Championship lie in a part of the save file that the original game leaves empty; the campaign's
save stays as it was. Code: [cards/custom](cards/custom), test: `cards/tests/deck_recipes.py`.

## Starter decks

The game draws three decks at random when a campaign begins. Ours take their places: Verdant Dominion (EARTH), Crimson Inferno (FIRE) and
Tidal Depths (WATER), 40 cards and a Convergence Sovereign each ([cards/starter_decks.toml](cards/starter_decks.toml),
[report](research/starter-decks/WCT2004_THREE_ELEMENTAL_STARTER_DECKS_REPORT.md)). A campaign already begun changes nothing.
Delete the file and run `make_patch.py` to have random decks again.

## Duel effects and card animations
The app draws them over the finished picture; the game's own data and rules are not touched.

- `native/duel_effects.cpp`: Normal, Tribute, Special, Ritual, Fusion and Convergence Summons, their materials, strong and
  famous monsters, attacks, direct attacks, destroyed cards, Life Points, victory and defeat.
- `native/card_effects.cpp`: key cards. Raigeki, Dark Hole, Heavy Storm, Monster Reborn, Harpie's Feather Duster, Mirror Force,
  Magic Cylinder, Pot of Greed, Graceful Charity, Swords of Revealing Light, Torrential Tribute, Ring of Destruction, Mystical
  Space Typhoon, Solemn Judgment, Trap Hole, Bottomless Trap Hole, Change of Heart, Premature Burial, Call of the Haunted,
  Raimei and the Spells that burn Life Points. The duel waits until such an animation has played.

In-game menu > Game > Duel effects: Full, Short (twice as fast) or Off (the original picture, no waiting). The addresses are
the European ROM's; the USA ROM plays without effects.

## Card pictures

The game draws every small card in a duel with the same dark box where its
picture should be. The app fills nearly the whole card with the card's own
picture, made from the ROM while it runs, so new cards get theirs too
(`native/card_art.cpp`). In-game menu > Game > Card pictures switches to small ones in the game's frame. Face-down cards keep their backs. European ROM only.

## Game speed
`native/game_speed.cpp` runs the game's main loop a second time in some frames.
Music and the picture rate stay normal. Pick Original, 1.25x (the default),
1.5x or 2x in the in-game menu under Game.

## Build
Clone `mstan/gbarecomp` (with submodules) and `mstan/recomp-ui` beside this
repository, install NDK 27.1.12297006 and SDK 35, then in this folder:

    ANDROID_HOME=<sdk> gradle assembleRelease -PgbaAbis=arm64-v8a

Without a release keystore the APK is signed with the build machine's debug key.
Export your save from the app's start screen before installing an APK from
another machine: Android makes you uninstall first, which deletes saves.

## How it runs
The game code is interpreted by gbarecomp's runtime. The repository's
`generated/` code is not used: it is from an older engine and covers about 520
functions, and the desktop port turns it off too (`GBARECOMP_FORCE_INTERP=1`).

gbarecomp is licensed for noncommercial use (PolyForm Noncommercial 1.0.0).

## Duel engine

[research/duel-engine.md](research/duel-engine.md) records how effects, chains and
triggers work inside the game, for making new card effects.
