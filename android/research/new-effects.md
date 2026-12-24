# New effects: status

* **Implemented**: the code exists.
* **Functional**: it works in a duel.
* **Verified**: it passed repeatable tests, including edge cases. Tests ran on
  the desktop build with the same card patch; phone results are listed apart.

| Card | Slot | Status | Seen on a phone |
|---|---|---|---|
| Arcane Suppression | Armored Zombie (no. 95) | Verified | not yet |
| Crimson Avenger | Corroding Shark (no. 523) | Verified | not yet |
| Abyssal Collector | | Not implemented | |
| Guardian of the Last Light | | Not implemented | |
| Temporal Reversal | | Not implemented | |

The ROM file is never changed. To get an original card back, remove its entry
from `cards/cards.toml` and run `make_patch.py` again.

## Arcane Suppression

> While this monster remains face-up on the field, your opponent cannot
> activate Spell Cards.

`cards/effects/arcane_suppression.s`, 156 bytes, runs in front of the check at
`0x0803E06C` and answers "no" for a Spell when the other side has this monster
face-up. It remembers nothing, so it ends by itself.

Rulings chosen: Spells may still be set. Spells already face-up go on working,
including effects used from the field. A Spell already on the chain resolves.

| Test | Result |
|---|---|
| Player: Normal, Continuous, Equip, Field and Quick-Play Spells from the hand | playable without it, blocked with it |
| Player: set Normal and Quick-Play Spells | same |
| Setting a Spell; activating a set Trap | still possible |
| Computer: every Spell in the game, 41 turns, some also already set | 0 activated, 289 checks refused (17 activated in the same turns without it) |
| Monster face-down, or on your own side | nothing blocked |
| Monster owned by one player and controlled by the other | follows the controller |
| Destroyed by battle or by Dark Hole | Spells work again after battle; leaves normally with Dark Hole |
| Call of the Mummy already face-up | its effect can still be used |
| Save state, program restarted, loaded | still blocked; released once the monster is gone |
| Three duels without the card, old patch against new | identical steps and duel memory |

Not tested: Ritual Spells beyond the blocked case (the test hand could not
perform a ritual either way), and a control-changing card played in a duel (the
result above was set up directly in memory).

## Crimson Avenger

> When this monster destroys an opponent's monster by battle and sends it to the
> Graveyard, inflict 500 damage to your opponent.

`cards/effects/crimson_avenger.s`, 260 bytes, in two parts. The first runs at
`0x0802BFF0`, where the game has just sent a monster to the Graveyard by battle,
and queues a trigger if the other fighter was this monster. The second is its
entry in the game's effect table and does the damage. The trigger is an ordinary
chain link and waits in the game's own list, so it is part of a save state.

The effect table has a fixed length. The entry takes the place of `0x1231`, a
card that is not in this game and that no code mentions.

Rulings chosen: it also triggers when both monsters are destroyed, and when the
opponent attacks into it. If it is destroyed by a Fiend beside Dark Ruler Ha Des,
its effect is cancelled, as Ha Des's text says.

| Test | Result |
|---|---|
| Wins its attack; target in attack, defense or face-down | 500 damage, after battle damage |
| Opponent attacks into it and loses | 500 damage |
| Both destroyed | 500 damage |
| Two Crimson Avengers destroy each other | 500 damage to each player |
| It loses; nothing is destroyed; direct attack; another monster wins | no effect damage |
| Computer's copy attacks in the computer's turn | 500 damage to the player |
| Banisher of the Light out, or Cockroach Knight destroyed (not sent to the Graveyard) | no effect damage |
| Its effect switched off (set in memory) | no effect damage |
| Beside Dark Ruler Ha Des: destroyed by a Fiend / wins | none / 500 damage |
| Together with Mystic Tomato, Sangan and Giant Germ | both effects resolve in one chain |
| Opponent at 800 LP | the damage ends the duel |
| Dark Hole destroys it and others | no effect damage |
| Save state while the trigger waits, program restarted, loaded | same result as without saving |
| Three duels without either new card, 0.5.0 patch against this one | identical steps and duel memory |
| Arcane Suppression, five Spells again | still blocked |

The fields for these tests were set up in memory; the battles were then played.
Not tested: the opponent answering the trigger with a Counter Trap, and a
control-changing card played in a duel.
