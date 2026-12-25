# Duelist Cup

Version 0.19.0. Options > Championship & Customise > Duelist Cup. Code: `cards/shadow/cup.c`, a part of the Shadow Encounters' module.

A tournament of the campaign's characters: you and fifteen others, knockout, four rounds. It stands beside the Convergence Championship and changes nothing there.

| | Convergence Championship | Duelist Cup |
|---|---|---|
| Duelists | 8 | 16 |
| Way | two groups of four, then semi-finals and final | knockout from the first duel |
| Decks of the others | their Championship decks | their campaign decks |
| Prize | one pack of the campaign's | five cards of the bosses' themes, those you do not own first |

## Rules

* Fifteen of the 28 are drawn, nobody twice, five from each third (1-10, 11-19, 20-28). Campaign progress does not matter.
* It gets harder: the first opponent is from the first third, the second from the first two; four of the five from the last third stand in the other half and can only be met in the final.
* One defeat ends the cup. A draw is played again. A duel that is left counts as lost.
* The other matches are decided in the moment your duel ends, by the strengths in `cards/championship.toml`, and saved with it.
* Left and right show the rounds: yellow won, red lost. After the cup A draws a new one.
* The prize never holds a Convergence Monster: those come only from Shadow Encounters. The campaign's records are not changed and no opponent is unlocked.
* A new campaign clears the cup and the number of cups won.

## Save block

64 bytes at `+0x4A00` and `+0x4B00`, written in turn, with counter and checksum. The bracket is worked out from the draw and 15 results each time.

## Tests

`python3 cards/tests/duelist_cup.py <rom> cups|cuts`, and play in the emulator by key presses.

| Test | Result |
|---|---|
| 400 cups with wins, defeats, draws and duels left, against a second implementation of the bracket | PASS |
| Decided matches never change; switched off and on in between | PASS |
| Prize: five different cards, never a Convergence Monster, given once, new ones first | PASS |
| Power cut at each write of the prize | PASS; 129 cuts inside the game's own save were not judged |
| Any byte of the newest copy damaged; both copies lost; new campaign | PASS |
| Campaign save the same but for the prize's cards; Shadow Encounters' block the same | PASS |
| In the game: a cup won with one draw; one lost in the second round; the pack; switched off in a duel | PASS |
| Five opponents' hands (Tea, Weevil, Pegasus, Ishizu, Yami Yugi) are from their campaign decks | PASS |
| On a phone | NOT TESTED |

In the 201 simulated cups that somebody else won, 18 winners were from the first third, 70 from the second and 113 from the last.
