# New effects: status

* **Implemented**: the code exists.
* **Functional**: it works in a duel.
* **Verified**: it passed repeatable tests, including edge cases. Tests ran on
  the desktop build with the same card patch; phone results are listed apart.

| Card | Slot | Status | Seen on a phone |
|---|---|---|---|
| Arcane Suppression | Armored Zombie (no. 95) | Verified | not yet |
| Crimson Avenger | | Not implemented | |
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
