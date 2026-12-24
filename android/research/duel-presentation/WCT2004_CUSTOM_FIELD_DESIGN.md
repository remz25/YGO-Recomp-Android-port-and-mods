# WCT2004: duel fields, mats and card backs, design

**State: proposed.** Four sample fields ran in a throwaway copy; they are not in the project.

## What the game has

| No. | Look | Used by |
|---|---|---|
| 0 | blue stone | opponents 1-5 (Level 1) |
| 1 | red with barbed wire | 6-10 (Level 2) |
| 2 | dark, wire mesh | 11-14 (Level 3) |
| 3 | black with green eyes | 15-19 (Level 4, the Ghouls) |
| 4 | **Egyptian hieroglyphs**, blue | 20-23 (Level 5) |
| 5 | black with golden lights | 24-28 (Level 6) |
| 6 | light blue technical pattern | no campaign opponent |

## How a field is made

A picture of 32x32 pixels whose edges fit together, at most 15 colours. The game repeats it and lets it drift.
A larger pattern, up to 64x64 (64 tiles), would fit into the free tiles; that needs a test.
Because the pattern repeats and the mat lies on top, a field can suggest a place (lava, waves, circuit lines), but **not show a room or stands**.

## Proposal: 9 fields

| Field | Made from | Mat colour | Unlocked by |
|---|---|---|---|
| Classic ("as in the campaign") | the game's choice by Level | original | from the start |
| Seven original fields, free choice | numbers 0-6 | original | after beating each Level's opponents once |
| KaibaCorp arena | new: steel and light lines; or no. 6 | cold blue | Kaiba beaten |
| Egyptian temple | no. 4 in gold and sand | sand | Ishizu and Shadi beaten |
| Dark magical arena | new: violet circles | violet-grey | Yami Yugi beaten |
| Forest | **sample exists** | sand green | Weevil beaten |
| Ocean | **sample exists** | light blue | Mako beaten |
| Volcano | **sample exists** | warm rose | Joey beaten |
| Tournament stadium | new: rows of lamps, as a pattern | gold | first Championship won |
| Convergence arena | **sample exists**: black and crimson | crimson | first Convergence Summon in a won duel, or a Championship won |

"Beaten" is read from the campaign's records each time. Only the choice has to be stored. The Convergence condition would need one new byte.

## Rules for the choice

1. Your choice applies to all duels, or "Classic" leaves it to the game.
2. Championship: the stadium for the group, the Convergence arena for the final, unless you switched that off. (**Your decision**)
3. A field never changes ATK, DEF or effects. It is only the picture; the rules never read it.

## Mats

* **Colours: Easy.** One palette with 16 colours. Yellow phase letters and digits stay as they are, for legibility.
* **Other frames: Moderate.** 55 tiles; the zones have to stay where the cursor and the cards expect them.
* A mat could be chosen separately or belong to the field. Recommended: **belongs to the field**, with one switch "original mat". Fewer menus, and the colours always fit.

## Card backs

Built in 0.15.0 in a simpler way than designed here: only the pattern's seven colours change, which no frame uses. No new
pictures were needed. The design as it was:

* The small back is 16 tiles (512 bytes) for upright cards; further sizes for turned, moving and enlarged cards follow at `0x08678BCC` and later. All have to be drawn, or a card changes its back while it moves.
* Five places in the code use the small one, three to eight its palettes. The palettes are shared with the small card frames, so a new back may use only those colours, or gets the free palette 9. [Open: is it free in all duel screens?]
* Both players would show the same back. Different backs for the two sides need twice the tiles: Difficult.
* Proposal: Classic, Crimson (Convergence), Thousand Eyes (violet), Gold (Championship winner).

## Tests before release

Every field with every card frame, face-up and face-down, defence position, highlighted zones, card lists, large card, damage calculation, all 28 opponents, both Android orientations.
