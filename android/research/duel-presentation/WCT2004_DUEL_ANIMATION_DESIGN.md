# WCT2004: duel animations, design

**State: proposed.** Only the four card animations of earlier versions exist: Raigeki, Dark Hole, Heavy Storm, Monster Reborn.

## Way

The app draws over the game's picture and starts exactly when the game begins the matching display command (the numbers are in the [feasibility report](WCT2004_DUEL_PRESENTATION_FEASIBILITY.md)).
The game itself is not changed, so the rules, the computer and Convergence Summoning cannot be affected. The four existing animations have worked like this since 0.4.0.

Pixel style: drawn in the game's 240x160 grid, few colours, hard edges.

## Effects

| Moment | Proposal | Extra waiting | Class |
|---|---|---|---|
| Normal Summon | ring of light and a little dust in the zone, in the colour of the Attribute | none | Moderate |
| Set | short shadow | none | Easy after the first |
| Tribute Summon | the tributes become sparks that fly to the new monster's zone | none, fits into 0x70 and 0x4C | Moderate |
| Special Summon | a rift opens behind the large card | none | Moderate |
| Ritual Summon | violet circle with signs, candles | none | Moderate |
| Fusion Summon | two streams of colour twist into one | none | Moderate |
| **Convergence Summon** | one ray for each material in its Attribute's colour, meeting in black and crimson | at most half a second | Moderate |
| Boss monsters (Level 7+, 2500+ ATK) | the picture shakes for a moment, flash at the edges | none | Easy after the first |
| Attack | trail behind the flying sword, impact at the target | none | Moderate |
| Direct attack | impact on the LP box, picture shakes | none | Easy after the attack |
| Destruction | the card breaks into tiles of its own picture | none | Moderate |
| Life Points | the lost amount rises from the box; red for damage, green for gain | none | Easy |
| Victory, defeat | light behind the text; gold for a final, the duelist's name for a boss | none | Uncertain: start not traced |

**One set of building blocks** instead of single animations: ring, sparks, ray, shards, shake, flash, number. Everything above is a combination. No effects for single monsters, except later perhaps the Convergence Monsters.

## How the summons are told apart

| Kind | Where it can be recognised |
|---|---|
| Ritual | the only Ritual Summon in the code, `0x0805B5AC` |
| Fusion | Polymerization's routine, before `0x080717B4` |
| Convergence | our own mark in the summon record (bit 8 of `0x02021C30`) |
| Tribute | command 0x70 came before |
| other Special Summon | `0x080717B4` without one of these |

## Settings (app menu, beside Game speed)

**Duel effects:** Full / Short / Off. Off is exactly the original. Vibration and picture shaking get their own switch, because some people do not tolerate them.

## Rules

1. Nothing covers a card the player has to read; no text is ever covered.
2. No effect waits for a button.
3. At most one large effect at a time; if a new one starts, the old one ends.
4. If an effect cannot start, the duel goes on as in the original.

## Tests

Each effect at 1x, 1.25x, 1.5x and 2x speed; both sides; five monsters destroyed at once; chains; save state in the middle of an effect; a whole duel with "Off" must give the same picture as without the feature; picture rate on a phone (**only you can test this**).
