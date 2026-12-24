# Convergence Summoning 0.11.0: test report

Tested on the patch that is in the 0.11.0 APK, running in the desktop build of the same engine. **Nothing here was tested on a phone.** The report for 0.10.0 is in this file's git history.

**How to read it.** The field, hand, Graveyard and set cards were placed through memory, then the action was played with buttons. In the tests marked *you answer*, the opponent's summon was started through memory, because the computer never makes one; your answer was given with buttons. "Witness" is a set Dark Hole that must stay untouched if no Arrival Effect happens.

## Faults from 0.10.0

| Fault | 0.11.0 |
|---|---|
| BUG-1: Solemn Judgment and Horn of Heaven could not answer the summon | Fixed. The Arrival Effect is queued only after everybody has answered |
| BUG-2: Bottomless Trap Hole looked at the wrong monster | Fixed by the same change |
| BUG-3: possible endless message after "The Attributes do not match" | Fixed |
| New, found and fixed while testing 0.11.0: if the opponent answered with a card that asks for a target (Ring of Destruction) and the monster survived, its Arrival Effect was lost | Fixed. The monster's own zone now remembers that its effect is still to come |

## Answers to the summon

| Test | Result |
|---|---|
| Solemn Judgment, *you answer* | PASS: summon negated, materials stay in the Graveyard, turn's summon used, witness untouched |
| Horn of Heaven, *you answer*, with a Tribute | PASS: the same |
| Bottomless Trap Hole, *you answer* | PASS: removed from play, witness untouched |
| Torrential Tribute, *you answer* and by the computer | PASS: all monsters destroyed, witness untouched |
| Ring of Destruction, *you answer*, on another monster | PASS: the monster survives and its Arrival Effect follows |
| Ring of Destruction by the computer | PASS: it was used while the materials were Tributed; the summon and the Arrival Effect followed, a second summon was refused |
| Ring of Destruction, *you answer*, on the Convergence Monster itself | NOT TESTED in 0.11.0 |
| You answering your own summon with your own card | BLOCKED: the game did not offer it with Ring of Destruction |

## Arrival Effects

| Card | Test | Result |
|---|---|---|
| Crimson Flame Emperor | destroy the opponent's card; your own card; nothing on the field | PASS, 3 cases |
| Tidal Sovereign | list shows only WATER monsters of your own Graveyard, no Convergence Monster; one goes to the hand | PASS |
| Ancient Verdant Dragon | list shows only EARTH monsters of Level 4 or lower in your own Deck; one is Special Summoned | PASS |
| Tempest Sky Sovereign | returns a monster; a face-up Spell; itself (to the Fusion Deck) | PASS, 3 cases |
| Celestial Radiance | +500 for itself and +500 for one more face-up LIGHT; face-down and opponent's LIGHT not counted | PASS |
| Abyssal Overlord | as Tidal Sovereign, with DARK | PASS |
| Ancient Verdant Dragon | no legal card in the Deck | PASS: nothing happens, play goes on |
| Tidal Sovereign | save state while the choice waits, program restarted, loaded, finished | PASS |

## Attribute Resonance

| Test | Result |
|---|---|
| All six cards: alone; one more; three more with one of the opponent's; four more | PASS, 24 values |
| Another Attribute, the opponent's side and face-down monsters do not count | PASS |
| Several different Sovereigns on one field; one of them leaves | PASS, ATK follows at once |
| Scroll of Bewitchment turns the FIRE monster beside the Emperor into LIGHT | PASS: 3100 to 2600 |
| Battle against Blue-Eyes White Dragon (3000) with 3100 | PASS: wins, 100 damage |
| The same with 2600 | PASS: loses, 400 damage |

## Everything from before, tested again

| Test | Result |
|---|---|
| Right, wrong, face-down, too few and mixed materials; B; NO, then YES | PASS |
| Recipes with two, three, different and equal Attributes | PASS, 5 recipes |
| Once per turn; again in the next turn; the opponent's mark does not count | PASS |
| Main Phase 2; full field; a Convergence Monster as material | PASS |
| Mask of Restrict, Jowgen, The Last Warrior from Another Planet, Banisher of the Light | PASS |
| Abyssal Collector reacts once, Guardian of the Last Light does not | PASS |
| Save state while choosing and after the summon, restarted | PASS |
| Polymerization, Fusion Gate, Cyber-Stein, Metamorphosis | PASS |
| Computer with the Emperor in its Fusion Deck | PASS |
| Three older duels, an older patch against the new one | PASS: same steps, same duel memory (one runs a frame later) |
| Several turns in one duel, 3 runs: Convergence Summon, end turn, computer's turn, next Convergence Summon | PASS: five of the six Sovereigns were summoned (Tempest Sky Sovereign only in its own tests), no freeze. The computer's turn and the next summon worked each time a turn was ended. The test script sometimes pressed on before a choice was finished; the game waited correctly |
| Random buttons, 2 runs | No use as evidence: the buttons kept opening the same card view. No freeze |

## Not tested

* A phone.
* The in-game save with the five new cards in a deck. The cards keep the numbers of the old ones, as with all new cards so far.
* A complete duel played by hand with the new cards.
* The Arrival Effects of the five new cards after each single answer. They share the code tested with the Emperor.

## Limits

* The computer never Convergence Summons. If it ever owns such a card on the field, it takes the first legal choice.
* **Save states from older versions do not load.** The game's own save does.
