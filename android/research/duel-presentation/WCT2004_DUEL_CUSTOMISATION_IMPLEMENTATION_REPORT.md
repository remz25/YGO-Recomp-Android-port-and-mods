# WCT2004: duel customisation, state and plan

## State (version 0.15.0)

"Tested" means in the emulator or in the desktop build of the app. Nothing here has been tried on a phone yet.

| Part | Implemented | Tested | Notes |
|---|---|---|---|
| Deck recipes, free names | yes | PASS: `cards/tests/deck_recipes.py` | 24 places, two copies of each |
| Seven original and eight new fields, mat colours | yes | PASS | opened by victories |
| Menu, unlocking | yes | PASS | Options > Championship & Customise |
| Card backs in seven colours | yes | PASS: a duel of 406 pictures is, pixel for pixel, the one of a ROM whose own colours were exchanged (Sapphire and Convergence) | places below |
| Effects for summons, battles, Life Points | yes, in the app | PASS in the emulator, see below | Full, Short, Off |
| Victory and defeat, boss and Championship final | yes, in the app | PASS for normal victory, boss victory and defeat; **final of the Championship NOT TESTED** | |
| Shaking of the picture | **no** | - | the app can only draw over the finished picture, not move it |
| Different card backs for the two players | **no** | - | both sides share one palette |

**Card backs.** The pattern alone uses colours 5 to 11 of palette `0x0867838C`; frames use the others. Three places load
them: the setup of the duel's screen (`0x0807A254`), the opponent's hand coming out of the dark (`0x0802743C`) and the way back
from a card's own page (`0x0807A3DC`, from the copy at `0x086B0714`).

**Effects.** Whole duels ran to their end with Full, Short and Off. A duel with Full and one with Off from the same start end
the same way (8000 to 1000 Life Points, turn 7), so the effects do not touch the duel.

Also PASS: five monsters destroyed one after another, a question about a chain in between, Short, and a state saved in the
middle of an animation, loaded during it and long after. Random keys for 63,000 frames in three duels, one with
each setting: 7 to 11 turns, no standstill.

## Plan, as it was before the work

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
