# WCT2004: duel customisation, state and plan

## State

| Part | Proposed | Tried in a throwaway copy | Implemented | Tested on a phone |
|---|---|---|---|---|
| Choosing one of the 7 original fields | yes | yes, by changing memory in a running duel: all seven appear correctly | **no** | no |
| New fields | yes | yes: Volcano, Ocean, Forest, Convergence, each with a mat colour | **no** | no |
| Card backs | yes | no | **no** | no |
| Summon, attack and other effects | yes | no; places and lengths measured | **no** (only the four older card animations) | no |
| Victory and defeat | yes | no | **no** | no |
| Deck recipes | yes | no; storage and check routines read in the code | **no** | no |
| Customisation menu | yes | no; the way is proven by the Championship entry | **no** | no |

The ROM patch, the app, cards, decks, campaign and save were **not changed** for this.

## Plan

Each stage is one commit and one test version; the version before it stays available.

| Stage | Content | Files and places | Main risk | Done when |
|---|---|---|---|---|
| 1 | **Deck recipes**: save, load, check, copy, delete, names from suggestions | new `cards/systems/recipes.s`, entry in Options, `make_patch.py` | losing a deck | all tests of the recipe design pass; campaign part of the save unchanged |
| 2 | Free names | letter screen in `recipes.s` | none for saves | names survive restart and export |
| 3 | **Fields**: seven originals, four new, mat colours, choice stored | new `cards/fields/`, picture list `0x08C4EA4C`, loader `0x0807A244` | cards hard to see | all fields seen with all card frames |
| 4 | Menu **Duel Customisation** with field, mat, recipes; unlocking | Options screen, `championship.s` as model | screen space in the menu | every entry reachable, Championship and Options as before |
| 5 | **Effects 1**: Normal Summon, attack, destruction, LP; setting Full/Short/Off | `native/`, app only | wrong moment at other speeds | "Off" gives the original picture |
| 6 | **Effects 2**: Tribute, Ritual, Fusion, Convergence, bosses | `native/` | the same | each kind is recognised correctly in duels |
| 7 | Card backs | `0x086783CC` and following | shared colours | no wrong colours on any duel screen |
| 8 | Finals and boss victories | first trace the end of a duel | unknown place | shown once, no key press lost |

**Changed against your suggested order:** the menu comes before the effects, because fields need it, and card backs come later, because they turned out harder than fields.

## Not recommended

* An own animation for each monster.
* Fields with a drawn room: the pattern repeats every 32 pixels.
* Different card backs for the two players in the first version.

## Decisions needed

1. Order and stages as above?
2. Unlock fields by victories, or have all from the start?
3. Championship with its own fields (stadium, final in the Convergence arena)?
4. "New game" keeps the recipes?
