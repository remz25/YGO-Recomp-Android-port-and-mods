# WCT2004: validation of the 28 campaign decks

Written by `cards/tests/campaign_decks.py`. It lets the patched game build each deck with its own routine and compares
the result with `cards/campaign_decks.toml`. This shows that the decks are complete and possible, **not** that the computer plays them well.

| No. | Opponent | Monsters | Spells | Traps | Main | Fusion Deck | Cards x3 / x2 / x1 | cards | list | groups | size | copies | fusion | ritual | strategy | Status |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Tea Gardner | 25 | 9 | 6 | 40 | 2x St. Joan | 3 / 10 / 11 | ok | ok | ok | ok | ok | ok | ok | ok | PASS |
| 2 | Tristan Taylor | 26 | 12 | 2 | 40 | 1x Karbonala Warrior | 0 / 14 / 12 | ok | ok | ok | ok | ok | ok | ok | ok | PASS |
| 3 | Ryou Bakura | 23 | 14 | 3 | 40 | - | 3 / 9 / 13 | ok | ok | ok | ok | ok | ok | ok | ok | PASS |
| 4 | Trusdale | 18 | 9 | 13 | 40 | - | 2 / 5 / 24 | ok | ok | ok | ok | ok | ok | ok | ok | PASS |
| 5 | Yugi Muto | 23 | 10 | 7 | 40 | 1x Gaia the Dragon Champion | 0 / 5 / 30 | ok | ok | ok | ok | ok | ok | ok | ok | PASS |
| 6 | Rex Raptor | 26 | 12 | 2 | 40 | 2x Bracchio-raidus | 4 / 9 / 10 | ok | ok | ok | ok | ok | ok | ok | ok | PASS |
| 7 | Espa Roba | 22 | 12 | 6 | 40 | - | 2 / 8 / 18 | ok | ok | ok | ok | ok | ok | ok | ok | PASS |
| 8 | Weevil Underwood | 25 | 10 | 5 | 40 | - | 3 / 7 / 17 | ok | ok | ok | ok | ok | ok | ok | ok | PASS |
| 9 | Bonz | 25 | 11 | 4 | 40 | - | 1 / 10 / 17 | ok | ok | ok | ok | ok | ok | ok | ok | PASS |
| 10 | Mako Tsunami | 25 | 9 | 6 | 40 | - | 4 / 7 / 14 | ok | ok | ok | ok | ok | ok | ok | ok | PASS |
| 11 | Mai Valentine | 23 | 13 | 4 | 40 | - | 3 / 8 / 15 | ok | ok | ok | ok | ok | ok | ok | ok | PASS |
| 12 | Bandit Keith | 22 | 13 | 5 | 40 | - | 1 / 11 / 15 | ok | ok | ok | ok | ok | ok | ok | ok | PASS |
| 13 | Joey Wheeler | 22 | 16 | 2 | 40 | 1x Thousand Dragon, 1x B. Skull Dragon, 1x Alligator's Sword Dragon | 1 / 8 / 21 | ok | ok | ok | ok | ok | ok | ok | ok | PASS |
| 14 | Maximillion Pegasus | 21 | 15 | 4 | 40 | 1x Thousand-Eyes Restrict | 2 / 7 / 20 | ok | ok | ok | ok | ok | ok | ok | ok | PASS |
| 15 | Arkana | 16 | 19 | 5 | 40 | - | 6 / 7 / 8 | ok | ok | ok | ok | ok | ok | ok | ok | PASS |
| 16 | Rare Hunter | 23 | 13 | 9 | 45 | - | 11 / 0 / 12 | ok | ok | ok | ok | ok | ok | ok | ok | PASS |
| 17 | Umbra & Lumis | 22 | 12 | 6 | 40 | - | 3 / 12 / 7 | ok | ok | ok | ok | ok | ok | ok | ok | PASS |
| 18 | Strings | 22 | 13 | 5 | 40 | 2x Humanoid Worm Drake | 5 / 5 / 15 | ok | ok | ok | ok | ok | ok | ok | ok | PASS |
| 19 | Odion | 14 | 4 | 27 | 45 | - | 4 / 9 / 15 | ok | ok | ok | ok | ok | ok | ok | ok | PASS |
| 20 | Ishizu Ishtar | 21 | 9 | 10 | 40 | 1x St. Joan | 4 / 9 / 10 | ok | ok | ok | ok | ok | ok | ok | ok | PASS |
| 21 | Marik Ishtar | 22 | 12 | 6 | 40 | - | 1 / 10 / 17 | ok | ok | ok | ok | ok | ok | ok | ok | PASS |
| 22 | Seto Kaiba | 21 | 12 | 7 | 40 | 2x Blue-Eyes Ultimate Dragon | 2 / 7 / 20 | ok | ok | ok | ok | ok | ok | ok | ok | PASS |
| 23 | Shadi | 22 | 11 | 7 | 40 | - | 3 / 5 / 21 | ok | ok | ok | ok | ok | ok | ok | ok | PASS |
| 24 | Simon | 21 | 13 | 10 | 44 | - | 6 / 4 / 18 | ok | ok | ok | ok | ok | ok | ok | ok | PASS |
| 25 | Yami Bakura | 19 | 17 | 6 | 42 | - | 1 / 11 / 17 | ok | ok | ok | ok | ok | ok | ok | ok | PASS |
| 26 | Yami Marik | 22 | 13 | 7 | 42 | - | 2 / 10 / 16 | ok | ok | ok | ok | ok | ok | ok | ok | PASS |
| 27 | Duel Computer | 24 | 11 | 9 | 44 | 2x Blue-Eyes Ultimate Dragon | 5 / 7 / 15 | ok | ok | ok | ok | ok | ok | ok | ok | PASS |
| 28 | Yami Yugi | 24 | 18 | 3 | 45 | - | 2 / 11 / 17 | ok | ok | ok | ok | ok | ok | ok | ok | PASS |

* **cards:** every card has a record and a Konami ID in the ROM. **list:** the game built exactly the list; there are no fillers.
* **groups:** monsters, Spells and Traps are what the list says. **size:** 40-60 and at most 20. **copies:** at most 3; more than one of a power card only where named below.
* **fusion:** the materials are in the deck, by the ROM's own table, and Polymerization too. **ritual:** Ritual Monster and Ritual Spell go together. **strategy:** the computer's strategy setting is the original one.

## Rituals and deliberate exceptions

| Opponent | Ritual | More than one copy of a power card |
|---|---|---|
| Maximillion Pegasus | 2x Relinquished with 2x Black Illusion Ritual | - |
| Arkana | - | 3x Change of Heart, 2x Dark Hole, 3x Monster Reborn, 3x Premature Burial, 2x Raigeki, 3x Snatch Steal, 2x Ring of Destruction |
| Rare Hunter | - | 3x Witch of the Black Forest, 3x Sangan, 3x Left Arm of the Forbidden One, 3x Left Leg of the Forbidden One, 3x Right Arm of the Forbidden One, 3x Right Leg of the Forbidden One, 3x Graceful Charity, 3x Pot of Greed |
| Umbra & Lumis | 2x The Masked Beast with 2x Curse of the Masked Beast | 2x Monster Reborn, 2x Premature Burial, 2x Ring of Destruction |
| Strings | - | 2x Monster Reborn, 2x Premature Burial |
| Odion | - | 3x Mirror Force |
| Seto Kaiba | - | 2x Monster Reborn, 2x Raigeki |
| Simon | - | 3x Witch of the Black Forest, 3x Sangan, 3x Graceful Charity, 3x Pot of Greed |
| Yami Bakura | - | 2x Dark Hole, 2x Monster Reborn, 2x Raigeki, 2x Magic Cylinder, 2x Ring of Destruction |
| Yami Marik | - | 2x Delinquent Duo |
| Duel Computer | - | 2x Cyber-Stein, 2x Premature Burial, 2x Ring of Destruction |
| Yami Yugi | 2x Magician of Black Chaos with 2x Dark Magic Ritual | 2x Dark Hole, 2x Monster Reborn, 2x Raigeki |
