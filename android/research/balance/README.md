# Balance

One file per group of Levels. **In the game since 0.12.0:** the stats of Levels 3 to 7 (474 cards, Level 5-6 capped at 2400), re-sorted opponents' lists, the Skull Servant group, and a search limit of 1700 for Sangan and the six recruiters. **Everything else is a proposal.**

| File | Content | Changes proposed |
|---|---|---|
| [Level 1-2](LEVEL_1_2_MONSTER_EFFECT_DATABASE.md) | new effects in four card groups | 13 cards, 3 more for later |
| [Level 3](LEVEL_3_MONSTER_ATK_DATABASE.md) | ATK | 160 of 192 |
| [Level 4](LEVEL_4_MONSTER_ATK_REVIEW.md) | ATK and packs | 142 of 251 |
| [Level 5-6](LEVEL_5_6_MONSTER_STAT_REVIEW.md) | ATK and DEF | 162 of 166 |
| [Level 7](LEVEL_7_MONSTER_REBALANCE_DATABASE.md) | ATK and effects for a Tribute Summon | 16 ATK, 15 effects |
| [Level 8+](LEVEL_8_PLUS_MONSTER_REBALANCE_DATABASE.md) | effects for bosses, stats stay | 11 of 21 |
| [Packs, opponents, AI](PACKS_OPPONENTS_AND_AI.md) | how the game hands out cards and builds decks | - |

Why 1700: after the rebalance most Level 4 monsters have 1600 to 1900 ATK, so a limit of 1500 would only reach weak cards. 1700 reaches the solid ones, while the strongest (1750 to 1900) still have to be drawn.

**Full hundreds (0.14.0):** every ATK and DEF this project gave a monster is a multiple of 100 now, rounded down (1660 -> 1600). It changed 256 monsters. The steps of 10 and 50 had only kept the old order inside a group, so many Level 4 monsters now share 1600. The reviews' card tables show the new values; their summaries and reasons describe the first version. In 0.15.0 the original game's own uneven values of Levels 1 to 6 followed (50 monsters, for example Dark Ruler Ha Des 2450 -> 2400). Level 7 and higher are as in the original game (15 of them are uneven, for example 2850).

Things that concern all of them:
* Levels 3 to 7 belong together. Changing one alone puts the Levels out of order.
* The computer's shared monster lists have a fixed order. They should be sorted again when ATK changes.
* 1700 ATK (Sangan, recruiters; 1500 before 0.12.0) and 1500 DEF (Witch of the Black Forest) are limits in other cards.
