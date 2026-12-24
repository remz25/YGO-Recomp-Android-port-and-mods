# WCT2004: deck recipes, design

**State: proposed.** Nothing is built.

## What the game has [Read]

| What | Where |
|---|---|
| Deck slots | save +0x100A, 256 bytes each: card numbers, 2 bytes each, Main and Fusion Deck in one list, at most 128 |
| Size of each deck | save +0x140A, 2 bytes each |
| Number of slots | the routines accept 0-3. Three are used; the fourth was empty in the test save |
| Count copies of a card | `0x08085600(deck, card)` |
| Add a card, respecting its limit | `0x08085650(deck, card)` |
| Take a card out | `0x080856C0(deck, card)` |
| **Check a deck** | `0x08085758(deck)`: 0 = fine, 1 = less than 40, 2 = more than 60, 3 = Fusion Deck over 20 |
| Copy limit of each card | save +0x0806 + card number, one byte |
| Cards you own | in the save as well; the exact place still has to be confirmed [Open] |

So you **already have three decks**. Recipes add a library behind them: a recipe is loaded *into* one of the three.

## A recipe

| Bytes | Content |
|---|---|
| 4 | signature and version |
| 16 | name, up to 15 letters |
| 2 | cards in Main and Fusion Deck |
| 160 | up to 60 + 20 card numbers |
| 2 | checksum |
| 8 | reserve |

192 bytes. **24 recipes with a second copy of each take 9,216 bytes** at save +0x2400 to +0x47FF; about 26 KB are free.
Two copies written in turn, as in the Championship: if the app is closed in the middle of writing, the older one stays valid.

## Menu

`Deck Recipes` shows the names with their card counts ("Dragon Deck 40+2"). A on a recipe:

| Action | What it does |
|---|---|
| Load | checks, shows the result, asks which of the three decks to replace, then asks "Overwrite?" |
| Save deck here | stores one of your three decks |
| View | Main Deck and Fusion Deck, missing cards marked |
| Rename | letter screen |
| Copy | into the next free place |
| Delete | asks first |

**Edit:** load it, change it in the game's own deck editor, save it back. A second editor for recipes would be much work for little gain.

New names start as "Recipe 1" and so on. A list of suggestions (Dragon Deck, Ritual Deck, Convergence Deck and the others from your list) saves typing.

## Check when loading

| Check | If it fails |
|---|---|
| all cards owned in the needed number | list: "Missing: Raigeki x1" |
| copy limit of each card | list |
| 40-60 in the Main Deck, at most 20 in the Fusion Deck | message |
| a card number no longer exists | list |

**Nothing is ever replaced or left out silently.** With missing cards you choose: cancel, or load the rest and complete it in the editor.

Ritual pairs and Fusion materials give a hint only, not an error.

After an update of ours a card slot can hold another card (as with the five Ritual cards). The recipe would then show the new card. So each recipe also stores which card set it was made with, in the reserve bytes, and warns.

## Backup outside the game

The recipes are part of the 32 KB save, so the app's existing **Export save** takes them along. Later possible: one recipe as text to share.

## Compatibility

* The campaign part of the save (0x0000-0x14AF) changes only when you load a recipe into a deck, and then by the game's own way of saving.
* Older app versions ignore the recipes and leave them in place [to be tested].
* "New game" in the game: recipes stay, unless you want them cleared. (**Your decision**)
* Championship: a recipe can be loaded between matches, as decks can be changed today.

## Tests

Save, load, copy, rename, delete at the first and last place; full library; damage of every byte of one copy; interruption at every byte written; decks of 40, 60 and 60+20 cards; missing cards; cards over the limit; campaign save identical before and after everything except loading; Convergence Monsters in the Fusion Deck.
