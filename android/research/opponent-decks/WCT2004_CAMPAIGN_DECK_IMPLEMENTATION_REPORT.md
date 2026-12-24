# WCT2004: campaign deck overhaul, implementation report

## Status

| | State |
|---|---|
| 28 deck lists in the game | **Implemented** |
| Lists, sizes, card kinds, Fusion materials, Ritual pairs | **Validated**: 28 of 28 PASS (automatic check of the decks as the game builds them) |
| Real duels | **Battle-tested**: 216 duels, all 28 opponents, by a script player on a computer |
| All 10 Fusion and 3 Ritual Summons by the computer | **Tested**: PASS |
| Seven cards in some decks that the computer does not use, or hardly | **Open**, see "Recommendations" |
| Phone, other languages, USA ROM, a whole campaign | **NOT TESTED** |

## What was changed

| File | Change |
|---|---|
| `cards/campaign_decks.toml` | the 28 lists, by card name |
| `cards/make_patch.py` | writes the lists to free space at the end of the ROM and points the game's own deck table (`0x08C483EC`, 12 bytes an opponent) to them |
| `cards/tests/campaign_decks.py` | lets the game build every deck and compares; writes the validation report |
| `cards/systems/ai.s` | *separate commits:* the computer plays draw cards, Heavy Storm and others better, chooses for its own Senju and Sonic Bird. See `../stronger-computer.md` |

The third value of each table row (what the computer looks out for with this opponent) is the original one for all 28.

**Not changed by the decks:** card values, effects, artwork, IDs, Convergence Summoning, Championship decks and rules, Fusion and Ritual rules, save format, unlock order, pack rewards, duel records, your deck.

**Going back:** without `cards/campaign_decks.toml` entries the game's own lists apply; they are never overwritten in the ROM, only no longer pointed to. 0.12.0 stays as commit `35778ac`.

## Problems in the requested lists

| Opponent | Requested | In the game | Reason |
|---|---|---|---|
| 11 Mai | Petit Dragon x2 | Harpie's Pet Dragon x2 | the request's own text names Harpie's Pet Dragon; Petit Dragon has nothing to do with her |
| 12 Keith | Oni Tank | Oni Tank T-34 | the only card of that name |

Everything else is exactly as requested. Seven decks have more than 40 cards because the request says so (42 to 45).

**Copy limits.** The game keeps a limit for each card in the save (43 cards at 1, 6 at 2, the rest 3). It applies to your decks, not to the opponents'. The requested decks of opponents 1-14, 20 and 23 keep it as well. These go beyond it, as requested:

| Opponent | More copies than a player may have |
|---|---|
| 15 Arkana | Change of Heart 3, Monster Reborn 3, Premature Burial 3, Snatch Steal 3, Dark Hole 2, Raigeki 2, Ring of Destruction 2 |
| 16 Rare Hunter | Exodia's limbs 3 each, Witch 3, Sangan 3, Graceful Charity 3, Pot of Greed 3, Upstart Goblin 3 |
| 17 Umbra & Lumis | Monster Reborn 2, Premature Burial 2, Ring of Destruction 2 |
| 18 Strings | Monster Reborn 2, Premature Burial 2 |
| 19 Odion | Mirror Force 3 |
| 21 Marik | Morphing Jar 2 |
| 22 Kaiba | Monster Reborn 2, Raigeki 2 |
| 24 Simon | Slate Warrior 3, Witch 3, Sangan 3, Graceful Charity 3, Pot of Greed 3 |
| 25 Yami Bakura | Dark Hole 2, Monster Reborn 2, Raigeki 2, Magic Cylinder 2, Ring of Destruction 2 |
| 26 Yami Marik | Morphing Jar 3, Delinquent Duo 2 |
| 27 Duel Computer | Slate Warrior 3, Premature Burial 2, Ring of Destruction 2 |
| 28 Yami Yugi | Slate Warrior 2, Dark Hole 2, Monster Reborn 2, Raigeki 2 |

## Stages

| Stage | Result |
|---|---|
| A Audit | names, IDs, counts of all lists checked against the 0.12.0 database; two names corrected |
| B Implementation | commit `5c21985` |
| C Validation | 28 of 28 PASS |
| D Duels | see [WCT2004_CAMPAIGN_DECK_BATTLE_TESTS.md](WCT2004_CAMPAIGN_DECK_BATTLE_TESTS.md) |
| E Final review | below |

## Final review

**Good:** every opponent plays its theme and no random fillers are left. All Fusion and Ritual decks can perform their summon.
The first ten opponents won 23 of 30 duels; in 0.12.0 it was 15. Level 6 won 13 of 15.

**Not good yet:**

1. **Pegasus is too weak** for Level 3 (won 2 of 8; in 0.12.0 5 of 8).
2. **Level 2 is stronger than Level 3** (14 of 15 against 6 of 12).
3. Some cards are dead in the computer's hands.

## Recommendations (nothing of this has been changed)

Every replacement is a card the computer is known to play.

| Opponent | Card | Smallest replacement | Why |
|---|---|---|---|
| 5, 6, 7, 12, 13, 14, 15, 21, 23, 26, 28 | Snatch Steal | Black Pendant | never played. For Keith Machine Conversion Factory, for Arkana Book of Secret Arts fits better |
| 22, 27 | Megamorph | Axe of Despair | never played |
| 12 Keith | 7 Completed x2 | Machine Conversion Factory, Limiter Removal | would hang the duel if the computer played it |
| 22, 27 | Cyber-Stein | keep, or any 1800 ATK Machine | in the original only a weak monster too |
| 25 Yami Bakura | Dark Necrofear | The Earl of Demise | a monster he can summon |
| 14 Pegasus | Manga Ryu-Ran x2 | Vorse Raider x2, from his original deck | without Toon World he has no strong monster. This is the change that should help him most |

These names must still be checked for three copies at most when they are put in. After a change, each opponent concerned has to be validated and dueled again.

## Checks after the change

| Check | Result |
|---|---|
| `campaign_decks.py` | PASS, 28 of 28 |
| `championship_decks.py` | PASS, Championship decks unchanged |
| `championship_draw.py`, 20 draws | PASS |
| `championship_league.py`, 4 tournaments and 1/200 of the tables | PASS |
| `championship_reward.py`, 1/40 of the cut points | PASS |
| `computer_choices.py`, 25 situations | PASS |
| Older duel tests (Convergence Summoning, new effects, animations) | 53 of 55 PASS. The other two play random keys; they get stuck at the start in the same way in 0.12.0 and prove nothing |
