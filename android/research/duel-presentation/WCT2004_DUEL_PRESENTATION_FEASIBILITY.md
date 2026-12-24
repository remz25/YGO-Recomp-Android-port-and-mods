# WCT2004: duel presentation, customisation and deck recipes, feasibility

**State: investigation. Nothing of this is in the game.** Your approval is needed before anything is built.

How sure: **[Seen]** observed in the running game, **[Read]** from its code or data, **[Prototype]** tried in a throwaway copy, **[Open]** not known yet.
Addresses are the European ROM's.

## Summary

| Feature | Class | In one sentence |
|---|---|---|
| Choose among the game's own 7 duel fields | **Easy** | they exist, and one variable selects them [Seen] |
| New duel fields | **Easy** | 16 small tiles and 16 colours each, 632 bytes; four samples ran [Prototype] |
| A field for each opponent or tournament | **Easy** | the game does it by Level already [Seen] |
| Duel mat in other colours | **Easy** | one palette [Prototype] |
| Duel mat with other shapes | **Moderate** | new tiles in the same places; the zones must not move |
| Card backs | **Moderate** | several sizes of the same picture, and shared colours |
| Deck recipes: save, load, copy, delete, check | **Moderate** | the game has deck slots, a check and copy limits; free save space is large |
| Naming recipes | **Moderate** | needs a small letter screen; none was found in the game |
| Recipes backed up outside the game | **Easy** | they are part of the save, which the app already exports |
| Summon, attack, destruction and LP effects | **Moderate** | drawn by the app over the game, like today's Raigeki |
| The same effects inside the ROM | **Difficult** | video memory is tight while a large card is shown |
| Separate Ritual, Fusion and Convergence presentation | **Moderate** | each has its own place in the code where it can start |
| Victory and defeat screens, finals, campaign bosses | **Uncertain** | the app can draw them; the moment to start was not traced yet |
| Unlocking by victories | **Easy** | can be worked out from records that exist |
| "Duel Customisation" menu | **Moderate** | same way as Options > Convergence Championship |
| Preview of a field in the menu | **Uncertain** | needs a test of the options screen's video memory |
| Field with large pictures (temple hall, stadium) | **Difficult** | only through a repeating pattern of at most a few hundred tiles, see "Limits" |
| Moving 3D-like arenas, an animation for each monster | **Not practical** | |

## Two places where something can be drawn

| | In the ROM | In the app |
|---|---|---|
| What | the game's own tiles and sprites | an extra layer over the picture (`native/card_effects.cpp`) |
| Limits | video memory, 16 colours a tile, 128 sprites | hardly any |
| Runs in | any emulator with our patch | our app only |
| Good for | fields, mats, card backs, menu, recipes | summon and attack effects, finals |
| Can be turned off | with a setting in the save | with a setting in the app's menu, like Game speed |

## The duel screen [Seen]

Graphics mode 0, four layers:

| Layer | Shows | Tiles used | Palette |
|---|---|---|---|
| BG0, at the back | **the field**: a pattern of 32x32 pixels, repeated, moving diagonally | 16 (numbers 86-101) | 4 |
| BG1 | **the mat**: frames of the zones, phase and LP boxes | 55 | 5 (and 0) |
| BG2 | cards, card backs, LP digits | 75 | 0-3 |
| BG3, in front | name bar, texts | 65 | 0 |

| What | Where |
|---|---|
| Load a field | `0x0807A244(number)`; the picture list with 7 entries is at `0x08C4EA4C` [Read] |
| Current field | low 4 bits of `0x0201E73C` [Seen] |
| Change the field during a duel | display command `0x080290B8` [Read] |
| Load everything of the duel screen | `0x0807A718` [Read] |
| Unpack a picture (palette, tiles, map) | `0x0807FC00`; used for fields and mat; the data is not compressed [Read] |
| Mat | `0x086A6638`; palette `0x086A6640` |
| Card back | tiles `0x086783CC` (small), more sizes behind it; palettes `0x0867838C`, `0x086783AC` |

### Limits

* **BG tiles:** 1,024, of which 149 were empty in a duel, 115 of them in one piece (441-555) [Seen]. Whether some screens of the duel use them for a moment is [Open].
* **Sprites:** 128, all taken by the game's list, most of them hidden. 384 empty sprite tiles (640-1023) in the idle state [Seen], but the large card picture of a summon or Spell needs room there.
* **Palettes:** 16 for layers and 16 for sprites. Nearly all are filled; only number 9 of each looked free, others hold colours of other screens.
* **ROM:** free from `0x00C58600` to `0x01000000`, about 3.6 MB less what our patch uses. A field costs 632 bytes. Space is no problem.

## The original animations [Seen]

The duel does its display work with 175 numbered commands (jump table `0x08031234`). Measured at original speed, 60 pictures a second:

| Moment | Command | Routine | Pictures | What you see |
|---|---|---|---|---|
| Normal Summon, Level 4 or lower | 0x90 | `0x080211E4` | 10 | the card is simply there |
| Tribute | 0x70 | `0x08022A30` | 43 | a small whirl takes the monster away |
| Tribute, Special, Ritual Summon | 0x4C | `0x080274DC` | about 200 | flash, then the large card |
| Spell or Trap activated | 0x4D | `0x08027A3C` | about 154 | the large card fades in and out |
| Attack on a monster | 0x1B | `0x0801CE24` | 83 | a sword flies, the word ATTACK |
| Direct attack | 0x1C | `0x0801D374` | 62 | DIRECT ATTACK |
| Damage calculation | 0x18 | `0x0801D744` | 15-22 | black screen, cards and ATK |
| Life Points change | 0x19 | `0x0801D778` | 63 | the number counts |
| Change of phase | 0x3C | `0x080291E0` | 105 | |

So the plainest moment is the most frequent one: the **Normal Summon has no effect at all**. That is where a short effect gains most.
Destroyed monsters: command 0x56 (`0x0801DE3C`, 27 pictures) after Raigeki; destruction by battle was not measured on its own.

## Save data

| Range in the 32 KB save | Use |
|---|---|
| 0x0000-0x14AF | the game's save. Four deck slots of 256 bytes from 0x100A, their sizes from 0x140A; copy limit of each card from 0x0806 [Read] |
| 0x2000-0x203F, 0x2100-0x213F | our Championship, two copies |
| the rest, about 26 KB | empty; survives a normal save [Seen] |

Recipes, unlocks and settings would get their own blocks there, written like the Championship's: two copies, signature, version, checksum. The game's own part stays untouched.
**Old saves keep working:** without our signature a block counts as empty.

## Risks

| Risk | Answer |
|---|---|
| A field makes cards hard to see | dark or calm patterns; every field is checked with cards of every colour |
| Field Spells | playing Umi, Forest, Yami and Mystic Plasma Zone does not change the picture [Seen], so a chosen field stays. A command that changes it exists; what uses it is [Open] |
| Loading a recipe loses the deck in use | never overwrite without asking; the old deck can go to a recipe first |
| Effects slow the duel down | they run during waiting times the game already has; setting: full, short, off |
| Effects drift apart from the game after a change of speed | start them from the command, not from a clock; test all four game speeds |
| USA ROM | other addresses: everything stays as in the original there, like today's animations |
| App save states | stop loading after a ROM patch changes; the in-game save does not |

## Recommendation

1. **Deck recipes** first: the most useful, and independent of all graphics.
2. **Fields and mat colours** next: the best effect for the least risk.
3. **Effects** in the app, starting with Normal Summon and attack.
4. Card backs, then finals and boss victories.

Details: [fields](WCT2004_CUSTOM_FIELD_DESIGN.md), [animations](WCT2004_DUEL_ANIMATION_DESIGN.md), [recipes](WCT2004_DECK_RECIPE_SYSTEM.md), [state and plan](WCT2004_DUEL_CUSTOMISATION_IMPLEMENTATION_REPORT.md).
