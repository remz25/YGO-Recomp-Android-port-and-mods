# Three elemental starter decks: report

A new campaign starts with these three decks. Choose one in the game's deck menu; all cards of all three are owned.

| Place | Deck | Convergence boss | List |
|---|---|---|---|
| 1 | EARTH: Verdant Dominion | Ancient Verdant Dragon | [EARTH](WCT2004_EARTH_STARTER_DECK.md) |
| 2 | FIRE: Crimson Inferno | Crimson Flame Emperor | [FIRE](WCT2004_FIRE_STARTER_DECK.md) |
| 3 | WATER: Tidal Depths | Tidal Sovereign | [WATER](WCT2004_WATER_STARTER_DECK.md) |

**Base:** the current version (0.15.0), not 0.12.0; going back would have lost later work.

## Substitutions

| Deck | Asked for | Now | Reason |
|---|---|---|---|
| FIRE | Fox Fire, 2 | Spirit of Flames, 2 | not in this game |
| FIRE | Raging Flame Sprite, 2 | Crimson Avenger, 2 | not in this game |
| FIRE | Flame Viper, 2 | Lady Assailant of Flames, 2 | EARTH in this game |
| FIRE | free place | Fushi No Tori, 1 | the only source of Life Points for Fire Princess |
| WATER | Salvage, 2 | The Shallow Grave, 2 | not in this game. Needs a monster in **both** Graveyards |
| WATER | free place | Sinister Serpent, 1 | returns to the hand each turn |

No card data, opponent's deck, reward or rule was changed.

## Originals and the way back

The game has no fixed starter decks: `0x080805D4` draws three at random (120 cards) when a campaign begins. Its code is unchanged
and still runs; ours takes the decks' places afterwards. Lists: `cards/starter_decks.toml`. Delete the file and run `make_patch.py` for three random
decks, or remove a `[[deck]]` from the end for one. Version before: commit `5c4ddee` (0.14.0), all random.
**A campaign already begun keeps its decks, cards and progress.**

## Tests (emulator; not yet on a phone)

| Check | Result |
|---|---|
| New game from an empty save: the three lists, 40 + 1 each, trunk = 123 cards, valid save, loaded again for duels | PASS |
| The game's own check accepts each deck; with 40 and 45 drawn cards before | PASS |
| UFO Turtle and Mother Grizzly: destroyed in battle, list of the right Attribute, chosen monster arrives | PASS |
| Little Chimera and Star Boy: +500 own Attribute, -400 the other | PASS |
| Spirit of Flames removes a FIRE monster and arrives | PASS |
| Fushi No Tori (1200) with Fire Princess: 1200 Life Points gained, 500 more damage | PASS |
| The Shallow Grave: own choice, both monsters face-down; not offered when one Graveyard has no monster | PASS |
| Each boss summoned in natural campaign duels with these decks | PASS: Dragon, Emperor and Sovereign |
| Crimson Flame Emperor: +500 (3100); destroys a Spell or Trap | PASS (the second in the older test `s1`) |
| Tidal Sovereign: list of WATER monsters only, card returns to the hand; 3400 with Star Boy | PASS |
| Wrong materials: cannot be confirmed; one material: no summon, nothing lost | PASS |
| Quick-play Spell asked for during the summon, answered YES and left again | PASS, the question returns and the summon goes on |
| Recipes, fields, card backs, campaign decks | PASS |
| Fusion Summon and the rest of the duel rules | not tested again: the patch differs from 0.15.0 only in the starter deck part |
| Umi details: Tornado Wall, The Legendary Fisherman, A Legendary Ocean's Levels | NOT TESTED; the game's own, unchanged effects |

## Balance

A simple test player: it summons the strongest Level 4 monster, attacks, uses Raigeki and the like, and Convergence Summons. It never
Tributes for Level 5 or higher, equips, plays Field Spells or answers with Traps. Results against opponents 1, 2, 6 and 11:

| Deck | Won | Lost | Undecided |
|---|---|---|---|
| EARTH | 6 | 15 | 1 |
| FIRE | 2 | 15 | 5 |
| WATER | 1 | 19 | 2 |

"Undecided": time limit, or for FIRE the test player could not use the list of Spirit of Flames (it works for people, see above).

**They are not even.** Verdant Dominion is the strongest, Crimson Inferno second; Tidal Depths suffers most from this player, because it needs Umi, Tributes
and Traps. So the order is likely, the distance is not. The sample is small.
Possible help, not done: Crimson Inferno has six monsters with 600 ATK or less; two of them could become Darkfire Soldier #1 (1700). Tidal Depths could
swap Psychic Kappa (400) for Swallowtail Spike Lizard (1900).
