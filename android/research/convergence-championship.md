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

## Phase 2: entry and duels

**Options > Convergence Championship.** It takes the free fourth row, or the third while the game
hides the limitation row. The first visit draws a tournament. After that the same seven come up.

The list of opponents is the campaign's own screen with the seven only, without "?". The numbers
at the right are the tournament's wins, losses and draws, not the campaign's. After a duel the
list comes back; B leads back to the options. A won duel gives no pack.

Any of the seven can be fought any number of times. Fixtures come with the standings in phase 3.

### How it is separated from the campaign

The tournament is a mode of the game's main loop of its own, like the campaign or the link duel.
Whether it runs is not a flag but the mode itself, so nothing can stay switched on by mistake.

| Place | Campaign | Tournament |
|---|---|---|
| `0x0808A350` who can be met | by campaign wins | the seven |
| `0x08088F94` end of the list | adds "?" | nothing |
| `0x0808AB20` special opponents | may replace the chosen one | never |
| `0x0808A788`, `0x0808AA30` record shown | campaign | tournament |
| `0x0808A0A0` result | campaign record and history | tournament block |
| packs, ending check | after the duel | not entered |
| `0x080855B4` new game | resets the save | also clears the tournament |

A duel starts only if the opponent is one of the seven and the start could be saved. The game's
check that the chosen deck is allowed runs first.

### Left duel or crash?

| What happens | Next start | Counts as |
|---|---|---|
| "Quit game" in the app's menu, then reopening | normal start, duel is gone | **loss**, noted when the Championship is opened |
| App swiped away or closed by Android | goes on in the duel | nothing |
| App crashes, is force-stopped, or the battery dies | goes on from the last snapshot | nothing |

The game itself has no reset during a duel. The app now takes a snapshot every 30 seconds and one
second after each save, so also right after a duel begins (`autosave_interval_seconds` in
`native/main.cpp`; the engine had this ready). A clean exit removes the snapshot's marker, a crash
leaves it. That is what tells the two apart.

### Tests

On a desktop build with the European ROM, unless noted.

| Check | Result |
|---|---|
| Whole way with buttons only: title, options, Championship, opponent, duel | PASS |
| Win, loss, draw (Life Points set to 0): tournament record right, back to the list | PASS |
| Duel lost naturally by an empty deck | PASS |
| Duel won naturally by battle | NOT TESTED |
| All 28 opponents started, finished, recorded | PASS, 28 of 28 |
| Campaign part of the save (5,296 bytes) identical after win, loss and draw | PASS |
| Campaign list, record, history and pack after a win, against 0.12.0 | PASS, the same |
| Duel left and app closed: one loss, only once | PASS |
| Process killed in a duel: goes on in the duel; killed again at once: the same | PASS |
| New game clears the tournament | PASS |
| Convergence Summon and Arrival effects in a tournament duel | PASS, 4 cases |
| Three logged duels against 0.12.0: every step and the duel memory | PASS, identical |
| 55 regression tests of cards and Convergence | 53 PASS. The two random-play tests FAIL: their random keys never get past the first turns. They failed the same way before this phase |
| Other languages, limitation row visible | NOT TESTED |
| Phone | NOT TESTED |

### Limits

1. **App save states** hold the whole machine. Loading an old one brings back the old tournament,
   so a loss can be undone that way.
2. **Up to 30 seconds** of a duel are repeated after a crash.
3. **A forced stop in Android's settings looks like a crash.** It repeats at most those seconds; it
   does not avoid the loss.
4. **Updating the app during a duel:** snapshots do not load after a patch update, so it counts as a loss.
   Finish the duel first.
5. The list is in order of opponent number, not of the draw.

## Phase 3: rounds, results, standings

The Championship now opens with a page of both groups. A goes to the next opponent, B back. The
opponent list shows only the one whose turn it is.

* **Two groups of four.** You are in group A with the first three drawn. Three rounds, in order of the draw.
* **3 points for a win, 1 for a draw.** Equal points: result between those duelists, then wins, then an
  order drawn once with the tournament. So there is always one clear order.
* **The other three matches of a round** are decided by chance in the moment your duel ends, and written to the save
  together with your result. Leaving or restarting cannot change them.
* **Strengths** of the duelists and the share of draws are in `cards/championship.toml`. They are our own
  judgement; change them freely and run `make_patch.py`.
* Only the 12 results are saved. The tables are worked out from them each time.
* Save block version 2. A block of version 1 (never released) is replaced by a new draw.

| Check | Result |
|---|---|
| All 11,664 complete tables (729 outcomes x 2 groups x 8 tie orders) against a second implementation | PASS |
| 900 random incomplete tables | PASS |
| 3,000 group stages: fixtures, records, nothing decided early or changed later | PASS |
| Simulated draws: 5.7-6.6%, set to 6%; the weakest win about 27%, the strongest about 67% | PASS |
| In the game: win-draw-win and three losses, tables on the screen | PASS |
| Duel left: a loss in the table, only once | PASS |
| Campaign save the same after every match; campaign win as in 0.12.0 | PASS |
| Two logged duels against 0.12.0 | PASS, identical |

Tests: `cards/tests/championship_draw.py` and `championship_league.py`.

## Phase 4: the knockout

* **Semi-finals:** first of group A - second of group B, first of B - second of A. Then the final.
* **A draw is replayed.** It goes into your record against that opponent, but nothing is decided: the same match comes
  again until there is a winner. A duel you leave is lost, here too.
* **The other semi-final** is decided together with yours, by strength and without draws.
* **If you are out,** in the group or later, the rest is decided at once and the page shows the champion. A then draws a
  new tournament.
* Left and right switch between the bracket and the final group tables.

| Check | Result |
|---|---|
| 6,000 whole tournaments against a second implementation: pairs, results, replays, champion | PASS |
| In the game: champion with one replayed draw; final lost; semi-final lost | PASS |
| Results never change afterwards; the others wait for your match | PASS |
| Campaign save the same after every match | PASS |

Test: `cards/tests/championship_league.py`.

## Phase 5: the reward

The champion chooses **one pack from the campaign's unlocked packs**, on the campaign's own pack screen, and opens it.
The tournament does not unlock any pack. No new tournament is drawn until the pack has been chosen.

**Only once, also after a crash.** The cards go into the campaign's save, "given" into the tournament's. These are two
writes. So the first step notes which checksum the campaign's save will have with the new cards. If
something interrupts it, opening the Championship compares: the same checksum means given, another one
means still owed.

| Check | Result |
|---|---|
| Final won, pack chosen: five cards, once; then a new tournament | PASS |
| App closed at the choice of packs: still owed | PASS |
| Power cut after each of the 5,424 single writes | PASS: never double, never lost |
| Campaign: win and pack with the same random state as 0.12.0 | PASS, whole save identical |
| Campaign: pack routine against the original, 100 random saves | PASS, identical |

Limits: if the interruption falls inside the game's own write of its save, that save is damaged as it would be
without the Championship. And if the campaign is played between an interruption in these milliseconds and the next
visit to the Championship, the checksum no longer fits and the pack can be chosen again.

Test: `cards/tests/championship_reward.py`.

## Phase 6: the opponents' decks

In the tournament 23 of the 28 opponents play some of our new cards (`cards/championship.toml`, `[[deck]]`). Their own
cards stay, the new ones take the place of random fillers or of cards named there. **Campaign decks are not changed.**

* Rare Hunter, Odion, Pegasus, Simon and Yami Marik keep their deck.
* No Convergence Monsters: the computer cannot Convergence Summon them.

| Check | Result |
|---|---|
| Campaign: all 28 decks built by the game, the same as without the hook | PASS |
| Championship: the 23 decks hold the cards of `championship.toml`, the other 5 are the campaign's | PASS |
| In the game: each of the 23 for 3-4 turns, only ending our own turns | PASS: no freeze; new cards came up in 5 of the duels (Clockwork Owl, Void Serpent, Volt Manta and others) |

Test: `cards/tests/championship_decks.py`.
