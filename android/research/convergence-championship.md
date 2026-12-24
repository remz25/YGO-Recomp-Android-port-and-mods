# Convergence Championship: how it works

Plan and reasons: [CONVERGENCE_CHAMPIONSHIP_FEASIBILITY.md](CONVERGENCE_CHAMPIONSHIP_FEASIBILITY.md).
Code: `cards/systems/championship.s`. Settings: `cards/championship.toml`.

## Phase 1: the draw

Seven of the 28 duelists are drawn, by the game's own difficulty tiers:

| Place | Group | Band | Drawn from |
|---|---|---|---|
| 1, 2, 3 | the player's | easy, medium, hard | tiers 0-1 (Tea to Mako), 2-3 (Mai to Odion), 4-5 (Ishizu to Yami Yugi) |
| 4, 5, 6, 7 | the other | easy, medium, medium, hard | the same |

So every tournament has 2 easy, 3 medium and 2 hard opponents, and the player always meets one
of each in the group. Nobody appears twice. Campaign progress does not matter: all 28 can come up.

The draw is saved at once and only replaced by a new tournament.

### Save block

64 bytes at save offset 0x2000, with a second copy at 0x2100, outside the 0x14B0 bytes the game
uses. The copies are written in turn. The one with the higher counter is used, if its signature,
version, checksum and opponents are sound; otherwise the other one.

| Offset | Content |
|---|---|
| 0, 4, 5 | "CVCH", version 1, active |
| 6 | opponent of the duel being played, 0 = none |
| 8 | counter |
| 12, 13 | duels lost by leaving them; duels not counted after a technical failure |
| 16-22 | the seven opponents |
| 24-51 | for each: total, wins, losses, draws |
| 60 | checksum |

### Tests

`cards/tests/championship_draw.py` runs the real code in a CPU emulator.

| Check | Result |
|---|---|
| 10,000 draws: 7 different opponents, all 1-28, right band in each place | PASS |
| Every opponent comes up, evenly inside its band | PASS |
| The draw stays the same when read again | PASS |
| Rest of the 32 KB save unchanged | PASS |
| Any single damaged byte in one copy: the other copy is used | PASS (64 of 64) |
| Writing cut off after any number of bytes: state before is kept | PASS (64 of 64) |
| Opponent 0, 29, 30, a double, or another version: refused | PASS |
| Existing bytes changed against 0.12.0 | none, the code is added behind the rest |
