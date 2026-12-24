# Convergence Sovereigns: what the engine allows

**Status: all six are built and tested on the desktop build (0.11.0).** This is the study
written before that. Results: [../CONVERGENCE_TEST_REPORT.md](../CONVERGENCE_TEST_REPORT.md).

What was decided: the slots below were taken (no opponent's deck uses those cards). Tempest
may return itself and must if it is the only face-up card. A Convergence or Fusion Monster
returned to the hand goes to the Fusion Deck; Tidal and Abyssal do not offer them. The
Emperor must destroy your own Spell or Trap if only yours are there.

## Result
All six cards can be made as designed. The base stats, two materials, Attributes and
Types all fit the card format. Three things are needed first: the response fix from
`../CONVERGENCE_TEST_REPORT.md`, five more card slots, and a few rulings.

## Shared parts
| Part | How | State |
|---|---|---|
| Summon and materials | existing `materials` line in `cards.toml` | works today |
| Arrival Effect | one per card, queued once the opponent has answered the summon. 0.10.0 queues it too early, so "not if negated" cannot be kept without the fix | prototype |
| Attribute Resonance | `0x0801A8E0` works out ATK from scratch each time it is asked, so nothing has to be updated when the field changes. Milus Radiant and similar cards add their 500 there. Ours needs a new hook | read |

Points to watch for Resonance:
* Asking for another monster's current Attribute runs the same routine. Two Sovereigns
  would ask each other for ever, so the hook must not count again while it is counting.
* Scroll of Bewitchment changes an Attribute, so the current one has to be used.

## Arrival Effects
| Card | Existing routine to build on (read) | New work |
|---|---|---|
| Crimson Flame Emperor | Mystical Space Typhoon, target `0x0803CF28`, result `0x08043A4C` | choice after the summon; replaces the 500 damage |
| Tidal Sovereign | Backup Soldier `0x08049D94` (list), `0x0802CF28` (to the hand) | list only WATER monsters |
| Ancient Verdant Dragon | Giant Rat `0x08049148` (list from the Deck, Special Summon) | EARTH, Level 4 or lower, no ATK limit |
| Tempest Sky Sovereign | Hane-Hane `0x08043B94`, return `0x0802C0D8` | any face-up card, Spells and Traps too |
| Celestial Radiance | gain LP `0x0802D158` | count face-up LIGHT monsters |
| Abyssal Overlord | as Tidal Sovereign | list only DARK monsters |

## Proposed slots
Crimson Flame Emperor keeps no. 131. The others would replace weak Fusion Monsters that
have no effect, are not named in the game's code, and are in one Fusion recipe each.
That recipe would be emptied. None is a material of another recipe.

| New card | Replaces | No. |
|---|---|---|
| Tidal Sovereign | Rare Fish (WATER, 1500) | 225 |
| Ancient Verdant Dragon | Flower Wolf (EARTH, 1800) | 473 |
| Tempest Sky Sovereign | Mavelus (WIND, 1300) | 266 |
| Celestial Radiance | Musician King (LIGHT, 1750) | 481 |
| Abyssal Overlord | Zombie Warrior (DARK, 1200) | 30 |

They were found in booster lists. No opponent's deck with them was found, but the place
and format of those decks is not confirmed, so this has to be checked before replacing.

## Rulings needed
1. **Tempest Sky Sovereign:** it is face-up itself, so it is always a legal choice. If it
   is the only face-up card, it would have to return itself.
2. **Fusion or Convergence Monsters "to the hand"** (Tempest, Tidal, Abyssal): such cards
   cannot be in a hand. Suggested: Tempest sends them to the Fusion Deck; Tidal and
   Abyssal do not offer them.
3. **Crimson Flame Emperor:** "on the field" includes your own Spells and Traps. If only
   yours are there, one of them would have to be destroyed.

## Limits
* The computer never Convergence Summons, so it will not use these cards.
* The two Tributed materials are normally in the Graveyard when the effect resolves, so
  Tidal and Abyssal nearly always have a choice, at least one of the materials.
