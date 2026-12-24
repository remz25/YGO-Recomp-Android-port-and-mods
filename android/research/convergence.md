# Convergence Summoning (European ROM, BYWP)

A new way to Special Summon: Tribute 2 or 3 of your own face-up monsters with the
right Attributes, take a Convergence Monster from the Fusion Deck. No Spell Card, once
per player and turn. Code: `cards/systems/convergence.s`. Proof levels are those of
[duel-engine.md](duel-engine.md); everything here was *seen running* unless marked.

**Status: implemented, functional, verified on the desktop build. Not yet on a phone.**

## For the player
Main Phase 1 or 2, press A on your Fusion Deck, choose **Convergence** (two choices
appear only if a Convergence Monster is in there), pick the monster, press A on each
material (A again takes it back), answer YES. B while choosing, or NO, costs nothing.

## Making more of them
Give a card in `cards/cards.toml` a `materials` line with 2 or 3 Attributes:

| Type | Example | |
|---|---|---|
| A | `["WATER", "WATER"]` | two of one |
| B | `["FIRE", "FIRE", "FIRE"]` | three of one |
| C | `["LIGHT", "DARK"]` | two different |
| D | `["FIRE", "WATER", "WIND"]` | three different |

`replaces` must name a Fusion Monster. Its Fusion recipe is emptied. Type and Level of
the materials are never looked at; the Attribute is the current one.
`effect` names the Arrival Effect: `arrival_destroy`, `arrival_recover`, `arrival_from_deck`,
`arrival_return` or `arrival_life` (`cards/systems/arrival.s`); without it there is none.
`resonance = true` gives +500 ATK for each other face-up monster of the card's Attribute.

## The game's own parts

| Address | What |
|---|---|
| `0x0201BFB4 + p*0x13C4` | player's data: +5 cards in the Fusion Deck, +0xE24 the cards, 8 bytes each. Room for 80 before the next list |
| `0x0201101A + deck*256` | the three saved decks, u16 per card, Fusion Monsters in the same list; counts at `0x0201141A` |
| `0x08062D08`, `0x08062D80` | A on a field place; its jump table by row (0xC = Fusion Deck) |
| `0x08062AE0`, `0x08062B84` | which actions a place offers; its jump table |
| `0x0803076C`, `0x080307A4` | runs the chosen action; its jump table. State at `0x0201E7A0` |
| `0x0803A0A8` | opens a card list; entries `0x02023030`, count `0x020234B0` |
| `0x0806E814` | field cursor; mask 0xF0 reaches only your own occupied Monster Zones |
| `0x08079C48`, `0x08079EC8` | message; YES/NO window |
| `0x0802B628` | Tribute. Also raises the event that Abyssal Collector listens to |
| `0x080311A4` commands 0x96, 0xA9 | show a card and take it out of the Fusion Deck |
| `0x080717B4` | Special Summon; record at `0x02021C20` |
| `0x08070D18` | finishes a summon. At `0x08070FB8` the monster is on the field and nobody has answered yet; the game queues Byser Shock's effect here |
| `0x0805F034` | is this player allowed to Special Summon? |
| `0x08C42EF0`, `0x08C430C8` | Fusion recipes: 59 with 2 materials, 4 with 3 |

## Changes to the game

| Address | Change |
|---|---|
| `0x08062DB0` | jump table: A on the Fusion Deck |
| `0x08062BB4` | jump table: actions of the Fusion Deck |
| `0x080307C8` | jump table: running the action |
| `0x0802FE30` | name of the action ("Convergence") |
| `0x0805C0EC` | Cyber-Stein's and Summoner of Illusions' list leaves our monsters out |
| `0x0805E058` | the same for Metamorphosis |
| `0x0803E9A0` | Cyber-Stein cannot be used if its list would be empty |
| `0x08070FB8` | the monster has arrived: use up the turn's summon, mark its zone (+0x97 bit 7) |
| `0x080342E0` | main loop, nothing left to carry out or answer: queue the Arrival Effect of marked monsters |
| `0x0801C72C` | ATK of a face-up monster: Attribute Resonance |
| Fusion recipes of the six replaced cards | emptied |
| no. 30, 131, 225, 266, 473, 481 | card data, text, picture, effect record |

New code sits in free ROM space behind the card texts. All of it is in the patch;
your ROM file is not changed.

RAM: one byte per player, `+0x15` of the player's data (`0x0201BFC9`, `0x0201D38D`),
holds (turn % 255) + 1 of the last Convergence Summon. No code of the game uses it
(*read*), it is cleared with the duel, and it is part of a save state. Nothing has to
be reset when a turn begins: the number no longer matches. Bit 8 of the summon
record's flags (`0x02021C30`) marks a Convergence Summon while it is carried out.
The chosen monsters are kept in Polymerization's own work variables at `0x0201AB6C`.

## Why the turn's summon is used up at 0x08070FB8
The first version did it as a last step. Torrential Tribute then destroyed the monster
before that step, and the player could summon again. The effect
is not queued there: anything waiting closes the window in which Solemn Judgment, Horn of
Heaven and Bottomless Trap Hole can answer. It is also not queued by the summon's own menu
step: a card used in answer takes over the menu (`0x0201E7A0`), and the step never comes.
The mark is in the monster's zone, so it disappears with the monster.

## Tests
All results: [../CONVERGENCE_TEST_REPORT.md](../CONVERGENCE_TEST_REPORT.md).

## Limits
* The computer never Convergence Summons.
* The menu and card still use the game's Fusion colours and the name "Fusion Deck".
* Once the list of monsters is open, B does not close it (as with Polymerization); pick
  one, then B.
* All new texts are English.

## The black and crimson frame (0.12.0)

`convergence_frame` in `cards.toml` gives four colours from dark to light. `make_patch.py`
recolours a copy of the Fusion frame for the big card, and `cards/systems/frame.s` picks it for
every card in the Convergence table. Hooks: 0x7BC10 (small card in windows), 0x7BC64 (field),
0x801FC (detail screen), 0x95568 (big card), 0x2DA34, 0x76F14 and 0x77114 (battle and effect
pictures). The small cards borrow the Ritual frame's tiles and palette and put the Ritual
colours back when a Ritual Monster is drawn.

Seen correct in the emulator: field in Attack and Defense, both players' cards, position
window, detail screen, battle screen, and Ritual and Fusion Monsters beside them. The small
number badge in card lists stays Fusion purple. Not tested: a Field Spell on the field.
