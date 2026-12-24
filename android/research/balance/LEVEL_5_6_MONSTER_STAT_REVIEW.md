# Level 5-6 Monster Stat Review

**Status: in the game since 0.12.0, with ATK and DEF capped at 2400 where the tables below say more. Unchanged: Jinzo, Dark Ruler Ha Des, Airknight Parshath, Guardian Sphinx, Catapult Turtle and Thunder Dragon. Monsters that were already above 2400 keep their ATK: Summoned Skull, Toon Summoned Skull and Cyber-Tech Alligator (2500), Dark Ruler Ha Des (2450). `cards/balance.toml` holds the values.** Every record below was read from the project's own ROM (European version). Original values are facts; proposed values are recommendations.

## Summary

|  | Monsters |
|---|---|
| Level 5 / Level 6 monsters in the ROM | 105 / 65 |
| Normal / Effect / Fusion / Ritual | 106 / 29 / 31 / 4 |
| Slots our mod already uses for other cards (left out below) | 4 |
| **Reviewed** | 166 |
| **Change proposed** | 162 |
| STANDARD_REBALANCE | 126 |
| ICONIC_REVIEW (famous or with an effect: look at these yourself) | 38 |
| EXTREME_SPECIALIST_PRESERVE (Millennium Shield, Labyrinth Wall) | 2 |
| DUPLICATE_SYNC | 0 |

## 1. Your list against the ROM

* Records in your list: 104. Found in the ROM by name: 104. The ID in the list equals this ROM's card number in 0 cases: **the list's IDs belong to another game and must not be used.**
* Pendulum Machine is in your list twice (795 and 796). This ROM has one record, no. 377. No two Level 3-6 records in this ROM share a name (only Dark Magician, Level 7, exists twice), so there are no alternate prints to keep in step.

* 67 Level 5-6 monsters of this ROM are not in your list, among them all Effect, Fusion and Ritual Monsters.

Different values:

None.
Not found under that name (missing from this game, or spelled differently):

None.
Unusual values such as 2030, 1530, 1460 and 1610 are valid: the ROM stores ATK and DEF in steps of 10, up to 5110.

## 2. How the new values were chosen

Both values land between 2100 and 2500. Stronger originals get a higher middle value, Level 6 a little more than Level 5. The gap between ATK and DEF is kept in a smaller form, so attackers stay attackers and defenders stay defenders. A value already inside the band is never lowered. Effect Monsters sit lower, because the effect is part of their strength. Two stay as they are because very low stats pay for the effect: Byser Shock and Reaper on the Nightmare.

## 3. Problems to know about

* **Two-Tribute monsters lose their point.** 31 Level 7-8 monsters have 2500 ATK or less, for example Dark Magician (2500), Seiyaryu (2500), Suijin (2500), Dark Magician (2500), Chakra (2450), Javelin Beetle (2450). After this change many one-Tribute monsters match them. Levels 7 and 8 should be planned together with this.
* **Our Convergence Monsters** have 2400-2700 ATK for two Tributes from the field. They stay useful through their effects, but their lead gets smaller.
* **Strong effects on strong bodies:** Jinzo (2400/2100), Dark Ruler Ha Des (2450/2150), Airknight Parshath (2250/2100) and Guardian Sphinx (2100/2400) gain DEF or ATK they never needed. Catapult Turtle at 2100/2250 can also Tribute itself for more damage. I would leave these five alone.
* **Thunder Dragon** (1600/1500) is found by Witch of the Black Forest through its DEF of 1500. That ends with the new DEF. In total 57 monsters leave Witch's reach.
* **Fusion:** no Fusion Monster falls behind its own Level 5-6 materials. Fusion Monsters named in the table were raised by the same rule.
* **Opponents:** average monster ATK in the deck: Tea 775 to 897, Tristan 879 to 1021, Bakura 994 to 1110, Rex 1156 to 1263, Mai 1582 to 1677, Keith 1814 to 1902, Arkana 1637 to 1743. The first opponents gain most, because their decks are filled with weak Level 5-6 monsters.

See [PACKS_OPPONENTS_AND_AI.md](PACKS_OPPONENTS_AND_AI.md) for how packs, unlocks and opponents' decks work.

## 4. Records

**Columns.** `No.` is the card's place in this ROM's card list; `ID` is the game's internal ID (hex). `Packs`: R = the pack's rare tier. `Fusion`: monsters it is a material for.

### Level 5 Normal Monsters (72)

| No. | ID | Name | Attr. | Type | ATK/DEF now | ATK/DEF new | Class | Reason | Fusion | Packs | In your list |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 14 | 0FB4 | Battle Steer | EARTH | Beast-Warrior | 1800/1300 | **2300/2100** | STANDARD_REBALANCE | attacker | - | 4, 18 | yes |
| 39 | 0FCD | Curse of Dragon | DARK | Dragon | 2000/1500 | **2350/2150** | ICONIC_REVIEW | attacker | Gaia the Dragon Champion | 2R, 16 | yes |
| 42 | 0FD0 | Illusionist Faceless Mage | DARK | Spellcaster | 1200/2200 | **2100/2400** | STANDARD_REBALANCE | defender | - | 4, 18 | yes |
| 52 | 0FDA | Hercules Beetle | EARTH | Insect | 1500/2000 | **2150/2350** | STANDARD_REBALANCE | defender | Kwagar Hercules | 14 | yes |
| 68 | 0FEA | Garoozis | FIRE | Beast-Warrior | 1800/1500 | **2300/2150** | STANDARD_REBALANCE | attacker | - | 14 | yes |
| 73 | 0FEF | Kairyu-Shin | WATER | Sea Serpent | 1800/1500 | **2300/2150** | STANDARD_REBALANCE | attacker | - | 18 | yes |
| 84 | 0FFB | King of Yamimakai | DARK | Fiend | 2000/1530 | **2350/2200** | STANDARD_REBALANCE | attacker | - | 4, 18 | yes |
| 86 | 0FFD | Dark Chimera | DARK | Fiend | 1610/1460 | **2250/2200** | STANDARD_REBALANCE | balanced | - | 14 | yes |
| 87 | 0FFE | Metal Guardian | DARK | Fiend | 1150/2150 | **2100/2400** | STANDARD_REBALANCE | defender | - | 14 | yes |
| 92 | 1003 | Zanki | EARTH | Warrior | 1500/1700 | **2200/2250** | STANDARD_REBALANCE | defender | - | 14 | yes |
| 93 | 1004 | Crawling Dragon | EARTH | Dragon | 1600/1400 | **2250/2150** | STANDARD_REBALANCE | balanced | - | 3, 16 | yes |
| 104 | 1010 | Spirit of the Winds | WIND | Spellcaster | 1700/1400 | **2250/2150** | STANDARD_REBALANCE | attacker | - | 14 | yes |
| 109 | 1015 | Doma The Angel of Silence | DARK | Fairy | 1600/1400 | **2250/2150** | STANDARD_REBALANCE | balanced | - | 3 | yes |
| 122 | 1022 | Ancient Tool | DARK | Machine | 1700/1400 | **2250/2150** | STANDARD_REBALANCE | attacker | - | 14 | yes |
| 124 | 1024 | Orion the Battle King | LIGHT | Fairy | 1800/1500 | **2300/2150** | STANDARD_REBALANCE | attacker | - | 14 | yes |
| 125 | 1025 | Ansatsu | EARTH | Warrior | 1700/1200 | **2300/2100** | STANDARD_REBALANCE | attacker | - | 14 | yes |
| 126 | 1026 | LaMoon | LIGHT | Spellcaster | 1200/1700 | **2100/2300** | STANDARD_REBALANCE | defender | - | 14 | yes |
| 129 | 1029 | Octoberser | WATER | Aqua | 1600/1400 | **2250/2150** | STANDARD_REBALANCE | balanced | - | 7 | yes |
| 148 | 103C | Akihiron | WATER | Aqua | 1700/1400 | **2250/2150** | STANDARD_REBALANCE | attacker | - | 13 | yes |
| 200 | 1072 | Mabarrel | DARK | Fiend | 1700/1400 | **2250/2150** | STANDARD_REBALANCE | attacker | - | 13 | yes |
| 280 | 10C4 | Gatekeeper | DARK | Machine | 1500/1800 | **2150/2300** | STANDARD_REBALANCE | defender | - | 13 | yes |
| 344 | 1109 | Megasonic Eye | DARK | Machine | 1500/1800 | **2150/2300** | STANDARD_REBALANCE | defender | - | 13 | yes |
| 346 | 110B | Yamadron | FIRE | Dragon | 1600/1800 | **2200/2300** | STANDARD_REBALANCE | defender | - | 13 | yes |
| 351 | 1110 | Millennium Shield | EARTH | Warrior | 0/3000 | 0/3000 | EXTREME_SPECIALIST_PRESERVE | wall | - | 13R | yes |
| 355 | 1114 | Labyrinth Wall | EARTH | Rock | 0/3000 | 0/3000 | EXTREME_SPECIALIST_PRESERVE | wall | - | 7R, 15 | yes |
| 364 | 111D | Dungeon Worm | EARTH | Insect | 1800/1500 | **2300/2150** | STANDARD_REBALANCE | attacker | - | 12 | yes |
| 365 | 111E | Monster Tamer | EARTH | Warrior | 1800/1600 | **2300/2200** | STANDARD_REBALANCE | balanced | - | 12 | yes |
| 371 | 1124 | Rude Kaiser | EARTH | Beast-Warrior | 1800/1600 | **2300/2200** | STANDARD_REBALANCE | balanced | - | 12 | yes |
| 372 | 1125 | Parrot Dragon | WIND | Dragon | 2000/1300 | **2350/2100** | ICONIC_REVIEW | attacker | - | 12 | yes |
| 384 | 1132 | Ocubeam | LIGHT | Fairy | 1550/1650 | **2200/2250** | STANDARD_REBALANCE | balanced | Kaminari Attack | 3 | yes |
| 388 | 1136 | Emperor of the Land and Sea | WATER | Reptile | 1800/1500 | **2300/2150** | STANDARD_REBALANCE | attacker | - | 12 | yes |
| 391 | 1139 | Leogun | EARTH | Beast | 1750/1550 | **2250/2200** | STANDARD_REBALANCE | balanced | - | 3, 16 | yes |
| 392 | 113A | Tatsunootoshigo | EARTH | Beast | 1350/1600 | **2150/2250** | STANDARD_REBALANCE | defender | - | 12 | yes |
| 393 | 113B | Saber Slasher | DARK | Machine | 1450/1500 | **2200/2200** | STANDARD_REBALANCE | balanced | - | 12 | yes |
| 410 | 114D | Dice Armadillo | EARTH | Machine | 1650/1800 | **2250/2300** | STANDARD_REBALANCE | balanced | - | 12 | yes |
| 420 | 1158 | Beautiful Beast Trainer | EARTH | Warrior | 1750/1500 | **2300/2200** | STANDARD_REBALANCE | balanced | - | 12 | yes |
| 424 | 115C | Metal Fish | WATER | Machine | 1600/1900 | **2200/2350** | STANDARD_REBALANCE | defender | - | 6 | yes |
| 425 | 115D | Bottom Dweller | WATER | Fish | 1650/1700 | **2250/2250** | STANDARD_REBALANCE | balanced | Deepsea Shark | 3 | yes |
| 427 | 115F | Mech Bass | WATER | Machine | 1800/1500 | **2300/2150** | STANDARD_REBALANCE | attacker | - | 12 | yes |
| 434 | 1166 | Spike Seadra | WATER | Sea Serpent | 1600/1300 | **2250/2150** | STANDARD_REBALANCE | attacker | - | 2, 16 | yes |
| 435 | 1167 | 30,000-Year White Turtle | WATER | Aqua | 1250/2100 | **2100/2400** | STANDARD_REBALANCE | defender | - | 12 | yes |
| 446 | 1172 | Bolt Escargot | WATER | Thunder | 1400/1500 | **2150/2200** | STANDARD_REBALANCE | balanced | - | 12 | yes |
| 450 | 1176 | Wing Eagle | WIND | Winged Beast | 1800/1500 | **2300/2150** | STANDARD_REBALANCE | attacker | - | 12 | yes |
| 454 | 117A | Queen Bird | WIND | Winged Beast | 1200/2000 | **2100/2350** | STANDARD_REBALANCE | defender | - | 6 | yes |
| 477 | 1191 | Peacock | WIND | Winged Beast | 1700/1500 | **2250/2200** | STANDARD_REBALANCE | balanced | - | 6 | yes |
| 480 | 1194 | Rainbow Marine Mermaid | WATER | Fish | 1550/1700 | **2200/2250** | STANDARD_REBALANCE | balanced | - | 12 | yes |
| 483 | 1198 | Morinphen | DARK | Fiend | 1550/1300 | **2250/2150** | STANDARD_REBALANCE | balanced | - | 3 | yes |
| 501 | 11AB | Sand Stone | EARTH | Rock | 1300/1600 | **2150/2250** | STANDARD_REBALANCE | defender | - | 2, 16 | yes |
| 509 | 11B3 | Spirit of the Mountain | EARTH | Spellcaster | 1300/1800 | **2100/2300** | STANDARD_REBALANCE | defender | - | 12 | yes |
| 512 | 11B6 | Togex | EARTH | Beast | 1600/1800 | **2200/2300** | STANDARD_REBALANCE | defender | - | 12 | yes |
| 526 | 11C4 | Misairuzame | WATER | Fish | 1400/1600 | **2150/2250** | STANDARD_REBALANCE | defender | - | 2 | yes |
| 541 | 11D3 | Steel Ogre Grotto #1 | EARTH | Machine | 1400/1800 | **2150/2300** | STANDARD_REBALANCE | defender | Metal Dragon | 2, 16 | yes |
| 561 | 11E7 | Crow Goblin | WIND | Winged Beast | 1850/1600 | **2300/2200** | STANDARD_REBALANCE | balanced | - | 11 | yes |
| 562 | 11E8 | Leo Wizard | EARTH | Spellcaster | 1350/1200 | **2200/2150** | STANDARD_REBALANCE | balanced | - | 11 | yes |
| 566 | 11EC | Dark Witch | LIGHT | Fairy | 1800/1700 | **2300/2250** | STANDARD_REBALANCE | balanced | - | 6 | yes |
| 577 | 11F7 | Giant Turtle Who Feeds on Flames | WATER | Aqua | 1400/1800 | **2150/2300** | STANDARD_REBALANCE | defender | - | 6 | yes |
| 598 | 120C | Hunter Spider | EARTH | Insect | 1600/1400 | **2250/2150** | STANDARD_REBALANCE | balanced | - | 3 | yes |
| 603 | 1211 | Rock Spirit | EARTH | Spellcaster | 1650/1900 | **2250/2350** | STANDARD_REBALANCE | defender | - | 11 | yes |
| 605 | 1213 | Succubus Knight | DARK | Warrior | 1650/1300 | **2250/2150** | STANDARD_REBALANCE | attacker | - | 2, 16 | yes |
| 606 | 1214 | Ill Witch | LIGHT | Spellcaster | 1600/1500 | **2250/2200** | STANDARD_REBALANCE | balanced | - | 11 | yes |
| 616 | 121E | Stone Ogre Grotto | EARTH | Rock | 1600/1500 | **2250/2200** | STANDARD_REBALANCE | balanced | - | 7 | yes |
| 617 | 121F | Winged Egg of New Life | LIGHT | Fairy | 1400/1700 | **2150/2250** | STANDARD_REBALANCE | defender | - | 11 | yes |
| 621 | 1223 | Trent | EARTH | Plant | 1500/1800 | **2150/2300** | STANDARD_REBALANCE | defender | - | 3 | yes |
| 622 | 1224 | Queen of Autumn Leaves | EARTH | Plant | 1800/1500 | **2300/2150** | STANDARD_REBALANCE | attacker | - | 11 | yes |
| 632 | 122E | Machine Attacker | EARTH | Machine | 1600/1300 | **2250/2150** | STANDARD_REBALANCE | attacker | - | 11 | yes |
| 715 | 12AA | Spikebot | DARK | Machine | 1800/1700 | **2300/2250** | STANDARD_REBALANCE | balanced | - | 9 | yes |
| 720 | 12B6 | Cyber-Tech Alligator | WIND | Machine | 2500/1600 | **2500/2200** | ICONIC_REVIEW | attacker | - | 7 | yes |
| 861 | 136B | Flame Champion | FIRE | Pyro | 1900/1300 | **2350/2100** | STANDARD_REBALANCE | attacker | - | 8 | yes |
| 864 | 136E | Mr. Volcano | FIRE | Pyro | 2100/1300 | **2400/2100** | STANDARD_REBALANCE | attacker | - | 8 | yes |
| 902 | 13A5 | Molten Behemoth | FIRE | Pyro | 1000/2200 | **2100/2350** | STANDARD_REBALANCE | defender | - | 14 | no |
| 907 | 13AE | Shapesnatch | DARK | Machine | 1200/1700 | **2100/2300** | STANDARD_REBALANCE | defender | - | 14 | no |
| 1007 | 146D | The Earl of Demise | DARK | Fiend | 2000/700 | **2350/2100** | STANDARD_REBALANCE | attacker | - | 11, 17 | yes |

### Level 5 Effect Monsters (16)

| No. | ID | Name | Attr. | Type | ATK/DEF now | ATK/DEF new | Class | Reason | Fusion | Packs | In your list |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 12 | 0FB2 | Swamp Battleguard | EARTH | Warrior | 1800/1500 | **2200/2100** | ICONIC_REVIEW | attacker, strong effect: low end | - | 4, 18 | no |
| 83 | 0FFA | Reaper of the Cards | DARK | Fiend | 1380/1930 | **2100/2300** | ICONIC_REVIEW | defender, strong effect: low end | - | 2R, 16R | no |
| 88 | 0FFF | Catapult Turtle | WATER | Aqua | 1000/2000 | **2100/2250** | ICONIC_REVIEW | defender, strong effect: low end | - | 4R, 18R | no |
| 357 | 1116 | Shadow Ghoul | DARK | Zombie | 1600/1300 | **2150/2100** | ICONIC_REVIEW | attacker, strong effect: low end | - | 4R, 18 | no |
| 412 | 114F | Thunder Dragon | LIGHT | Thunder | 1600/1500 | **2150/2100** | ICONIC_REVIEW | balanced, strong effect: low end | Twin-Headed Thunder Dragon | 4, 18R | no |
| 538 | 11D0 | Lava Battleguard | EARTH | Warrior | 1550/1800 | **2100/2200** | ICONIC_REVIEW | defender, strong effect: low end | - | 4, 18 | no |
| 697 | 128A | Invitation to a Dark Sleep | DARK | Spellcaster | 1500/1800 | **2100/2200** | ICONIC_REVIEW | defender, strong effect: low end | - | 9R, 17 | no |
| 713 | 12A8 | Deepsea Warrior | WATER | Warrior | 1600/1800 | **2150/2200** | ICONIC_REVIEW | defender, strong effect: low end | - | 9, 17 | no |
| 897 | 139F | Airknight Parshath | LIGHT | Fairy | 1900/1400 | **2250/2100** | ICONIC_REVIEW | attacker, strong effect: low end | - | 13R, 19R | no |
| 917 | 13CD | The Legendary Fisherman | WATER | Warrior | 1850/1600 | **2250/2150** | ICONIC_REVIEW | balanced, strong effect: low end | - | 9R, 17R | no |
| 992 | 1459 | Marie the Fallen One | DARK | Fiend | 1700/1200 | **2200/2100** | ICONIC_REVIEW | attacker, strong effect: low end | St. Joan | 10R, 17R | no |
| 1043 | 14B4 | Byser Shock | DARK | Fiend | 800/600 | 800/600 | ICONIC_REVIEW | low stats pay for the effect | - | 14 | no |
| 1075 | 1502 | Great Long Nose | DARK | Beast-Warrior | 1900/1700 | **2250/2150** | ICONIC_REVIEW | balanced, strong effect: low end | - | 13, 19 | no |
| 1093 | 152C | Giant Axe Mummy | EARTH | Zombie | 1700/2000 | **2150/2250** | ICONIC_REVIEW | defender, strong effect: low end | - | 14, 19 | no |
| 1095 | 152E | Guardian Sphinx | EARTH | Rock | 1700/2400 | **2100/2400** | ICONIC_REVIEW | defender, strong effect: low end | - | 14R, 19R | no |
| 1113 | 1571 | Helpoemer | DARK | Fiend | 2000/1400 | **2300/2100** | ICONIC_REVIEW | attacker, strong effect: low end | - | 15 | no |

### Level 5 Fusion Monsters (13)

| No. | ID | Name | Attr. | Type | ATK/DEF now | ATK/DEF new | Class | Reason | Fusion | Packs | In your list |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 15 | 0FB5 | Flame Swordsman | FIRE | Warrior | 1800/1600 | **2300/2200** | ICONIC_REVIEW | balanced | - | 1R, 16R | no |
| 85 | 0FFC | Barox | DARK | Fiend | 1380/1530 | **2150/2200** | STANDARD_REBALANCE | balanced | - | 14 | no |
| 378 | 112B | Giltia the D. Knight | LIGHT | Warrior | 1850/1500 | **2300/2200** | STANDARD_REBALANCE | attacker | - | 4 | no |
| 423 | 115B | Deepsea Shark | WATER | Fish | 1900/1600 | **2350/2200** | STANDARD_REBALANCE | attacker | - | 3 | no |
| 444 | 1170 | Kaminari Attack | WIND | Thunder | 1900/1400 | **2350/2150** | STANDARD_REBALANCE | attacker | - | 3 | no |
| 459 | 117F | Vermillion Sparrow | FIRE | Pyro | 1900/1500 | **2350/2200** | STANDARD_REBALANCE | attacker | - | 12 | no |
| 468 | 1188 | Pragtical | EARTH | Dinosaur | 1900/1500 | **2350/2200** | STANDARD_REBALANCE | attacker | - | 12 | no |
| 492 | 11A2 | Cyber Saurus | EARTH | Machine | 1800/1400 | **2300/2150** | STANDARD_REBALANCE | attacker | - | 4, 18 | no |
| 549 | 11DB | Man-eating Black Shark | WATER | Fish | 2100/1300 | **2400/2100** | STANDARD_REBALANCE | attacker | - | 12 | no |
| 601 | 120F | Marine Beast | WATER | Fish | 1700/1600 | **2250/2200** | STANDARD_REBALANCE | balanced | - | 11 | no |
| 623 | 1225 | Amphibious Bugroth | WATER | Aqua | 1850/1300 | **2350/2100** | STANDARD_REBALANCE | attacker | - | 18 | no |
| 885 | 138B | Alligator's Sword Dragon | WIND | Dragon | 1700/1500 | **2250/2200** | STANDARD_REBALANCE | balanced | - | 11 | no |
| 1125 | 1598 | Reaper on the Nightmare | DARK | Zombie | 800/600 | 800/600 | ICONIC_REVIEW | low stats pay for the effect | - | 17 | no |

### Level 6 Normal Monsters (32)

| No. | ID | Name | Attr. | Type | ATK/DEF now | ATK/DEF new | Class | Reason | Fusion | Packs | In your list |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 11 | 0FB1 | Sword Arm of Dragon | EARTH | Dinosaur | 1750/2030 | **2300/2400** | STANDARD_REBALANCE | defender | - | 14 | yes |
| 22 | 0FBC | Summoned Skull | DARK | Fiend | 2500/1200 | **2500/2150** | ICONIC_REVIEW | attacker | B. Skull Dragon | 3R, 12R, 16R | yes |
| 33 | 0FC7 | Judge Man | EARTH | Warrior | 2200/1500 | **2450/2200** | ICONIC_REVIEW | attacker | - | 14 | yes |
| 79 | 0FF5 | Megazowler | EARTH | Dinosaur | 1800/2000 | **2300/2400** | STANDARD_REBALANCE | defender | - | 14 | yes |
| 89 | 1000 | Gyakutenno Megami | LIGHT | Fairy | 1800/2000 | **2300/2400** | STANDARD_REBALANCE | defender | - | 14 | yes |
| 367 | 1120 | Swordstalker | DARK | Warrior | 2000/1600 | **2400/2250** | STANDARD_REBALANCE | attacker | - | 12 | yes |
| 377 | 112A | Pendulum Machine | DARK | Machine | 1750/2000 | **2300/2400** | STANDARD_REBALANCE | defender | - | 12 | yes |
| 389 | 1137 | Ushi Oni | DARK | Fiend | 2150/1950 | **2400/2350** | STANDARD_REBALANCE | balanced | - | 12 | yes |
| 396 | 113E | Giant Mech-Soldier | EARTH | Machine | 1750/1900 | **2300/2350** | STANDARD_REBALANCE | balanced | - | 12 | yes |
| 411 | 114E | Sky Dragon | WIND | Dragon | 1900/1800 | **2350/2300** | STANDARD_REBALANCE | balanced | - | 12 | yes |
| 429 | 1161 | Sea King Dragon | WATER | Sea Serpent | 2000/1700 | **2400/2250** | STANDARD_REBALANCE | attacker | - | 12 | yes |
| 439 | 116B | Millennium Golem | EARTH | Rock | 2000/2200 | **2350/2400** | STANDARD_REBALANCE | defender | - | 12 | yes |
| 458 | 117E | Air Eater | WIND | Fiend | 2100/1600 | **2400/2200** | STANDARD_REBALANCE | attacker | - | 12 | yes |
| 469 | 1189 | Garvas | EARTH | Beast | 2000/1700 | **2400/2250** | STANDARD_REBALANCE | attacker | - | 12 | yes |
| 502 | 11AC | Boulder Tortoise | WATER | Aqua | 1450/2200 | **2150/2450** | STANDARD_REBALANCE | defender | - | 12 | yes |
| 504 | 11AE | Turtle Bird | WATER | Aqua | 1900/1700 | **2350/2250** | STANDARD_REBALANCE | balanced | - | 12 | yes |
| 506 | 11B0 | Monstrous Bird | WIND | Winged Beast | 2000/1900 | **2350/2350** | STANDARD_REBALANCE | balanced | - | 12 | yes |
| 510 | 11B4 | Neck Hunter | DARK | Fiend | 1750/1900 | **2300/2350** | STANDARD_REBALANCE | balanced | - | 12 | yes |
| 513 | 11B7 | Flame Cerebrus | FIRE | Pyro | 2100/1800 | **2400/2300** | STANDARD_REBALANCE | attacker | - | 4 | yes |
| 539 | 11D1 | Tyhone #2 | FIRE | Dragon | 1700/1900 | **2250/2350** | STANDARD_REBALANCE | defender | - | 6 | yes |
| 555 | 11E1 | B. Dragon Jungle King | EARTH | Dragon | 2100/1800 | **2400/2300** | ICONIC_REVIEW | attacker | - | 12 | yes |
| 559 | 11E5 | Ancient One of the Deep Forest | EARTH | Beast | 1800/1900 | **2300/2350** | STANDARD_REBALANCE | balanced | - | 6 | yes |
| 611 | 1219 | Nekogal #2 | EARTH | Beast-Warrior | 1900/2000 | **2350/2350** | STANDARD_REBALANCE | balanced | - | 11 | yes |
| 629 | 122B | Royal Guard | EARTH | Machine | 1900/2200 | **2300/2450** | STANDARD_REBALANCE | defender | - | 11 | yes |
| 675 | 126E | Meteor Dragon | EARTH | Dragon | 1800/2000 | **2300/2400** | STANDARD_REBALANCE | defender | Meteor B. Dragon | 10 | yes |
| 677 | 1270 | Firewing Pegasus | FIRE | Beast | 2250/1800 | **2450/2250** | STANDARD_REBALANCE | attacker | - | 10 | yes |
| 694 | 1285 | Steel Ogre Grotto #2 | EARTH | Machine | 1900/2200 | **2300/2450** | STANDARD_REBALANCE | defender | - | 8, 15 | yes |
| 862 | 136C | Twin-Headed Fire Dragon | FIRE | Pyro | 2200/1700 | **2450/2250** | STANDARD_REBALANCE | attacker | - | 8 | yes |
| 916 | 13CA | Amphibian Beast | WATER | Fish | 2400/2000 | **2450/2300** | STANDARD_REBALANCE | attacker | - | 10, 17 | yes |
| 924 | 13E4 | Gadget Soldier | FIRE | Machine | 1800/2000 | **2300/2400** | STANDARD_REBALANCE | defender | - | 10 | yes |
| 986 | 1453 | Empress Mantis | WIND | Insect | 2200/1400 | **2450/2150** | STANDARD_REBALANCE | attacker | - | 10 | yes |
| 1068 | 14E5 | Luster Dragon | WIND | Dragon | 2400/1400 | **2500/2200** | ICONIC_REVIEW | attacker | - | 12R, 19R | no |

### Level 6 Effect Monsters (13)

| No. | ID | Name | Attr. | Type | ATK/DEF now | ATK/DEF new | Class | Reason | Fusion | Packs | In your list |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 63 | 0FE5 | Harpie Lady Sisters | WIND | Winged Beast | 1950/2100 | **2250/2300** | ICONIC_REVIEW | balanced, strong effect: low end | - | 3R, 16R | no |
| 395 | 113D | Machine King | EARTH | Machine | 2200/2000 | **2350/2250** | ICONIC_REVIEW | balanced, strong effect: low end | - | 18 | no |
| 485 | 119A | Dragon Seeker | DARK | Fiend | 2000/2100 | **2250/2300** | ICONIC_REVIEW | balanced, strong effect: low end | - | 18 | no |
| 689 | 127F | Toon Summoned Skull | DARK | Fiend | 2500/1200 | **2500/2100** | ICONIC_REVIEW | attacker, strong effect: low end | - | 7R, 15R | no |
| 702 | 1296 | Jinzo | DARK | Machine | 2400/1500 | **2400/2100** | ICONIC_REVIEW | attacker, strong effect: low end | - | 8R, 15R | no |
| 704 | 1299 | The Fiend Megacyber | DARK | Warrior | 2200/1200 | **2350/2100** | ICONIC_REVIEW | attacker, strong effect: low end | - | 9R, 17R | no |
| 707 | 129E | Dark Magician Girl | DARK | Spellcaster | 2000/1700 | **2300/2200** | ICONIC_REVIEW | attacker, strong effect: low end | - | 7R | no |
| 719 | 12B4 | Total Defense Shogun | DARK | Warrior | 1550/2500 | **2150/2500** | ICONIC_REVIEW | defender, strong effect: low end | - | 18R | no |
| 898 | 13A0 | Fairy King Truesdale | WATER | Plant | 2200/1500 | **2400/2100** | ICONIC_REVIEW | attacker, strong effect: low end | - | 13R | no |
| 923 | 13E3 | Beast of Gilfer | DARK | Fiend | 2200/2500 | **2250/2500** | ICONIC_REVIEW | defender, strong effect: low end | - | 13 | no |
| 1015 | 1483 | Soul of Purity and Light | LIGHT | Fairy | 2000/1800 | **2300/2200** | ICONIC_REVIEW | balanced, strong effect: low end | - | 11, 17 | no |
| 1044 | 14B5 | Dark Ruler Ha Des | DARK | Fiend | 2450/1600 | **2450/2150** | ICONIC_REVIEW | attacker, strong effect: low end | - | 12R, 19R | no |
| 1089 | 1526 | Dark Dust Spirit | EARTH | Zombie | 2200/1800 | **2350/2200** | ICONIC_REVIEW | attacker, strong effect: low end | - | 14, 19 | no |

### Level 6 Fusion Monsters (16)

| No. | ID | Name | Attr. | Type | ATK/DEF now | ATK/DEF new | Class | Reason | Fusion | Packs | In your list |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 91 | 1002 | Rabid Horseman | EARTH | Beast-Warrior | 2000/1700 | **2400/2250** | STANDARD_REBALANCE | attacker | - | 4, 18 | no |
| 219 | 1085 | Roaring Ocean Snake | WATER | Aqua | 2100/1800 | **2400/2300** | STANDARD_REBALANCE | attacker | - | 3, 16 | no |
| 397 | 113F | Metal Dragon | WIND | Machine | 1850/1700 | **2350/2300** | STANDARD_REBALANCE | balanced | - | 2, 16 | no |
| 428 | 1160 | Aqua Dragon | WATER | Sea Serpent | 2250/1900 | **2450/2300** | STANDARD_REBALANCE | attacker | - | 12 | no |
| 451 | 1177 | Punished Eagle | WIND | Winged Beast | 2100/1800 | **2400/2300** | STANDARD_REBALANCE | attacker | - | 4 | no |
| 453 | 1179 | Crimson Sunbird | FIRE | Winged Beast | 2300/1800 | **2450/2250** | STANDARD_REBALANCE | attacker | - | 12 | no |
| 457 | 117D | Soul Hunter | DARK | Fiend | 2200/1800 | **2450/2300** | STANDARD_REBALANCE | attacker | - | 12 | no |
| 493 | 11A3 | Bracchio-raidus | WATER | Dinosaur | 2200/2000 | **2400/2350** | STANDARD_REBALANCE | balanced | - | 12 | no |
| 505 | 11AF | Skullbird | WIND | Winged Beast | 1900/1700 | **2350/2250** | STANDARD_REBALANCE | balanced | - | 12 | no |
| 515 | 11B9 | Mystical Sand | EARTH | Rock | 2100/1700 | **2400/2250** | STANDARD_REBALANCE | attacker | - | 12 | no |
| 517 | 11BB | Kwagar Hercules | EARTH | Insect | 1900/1700 | **2350/2250** | STANDARD_REBALANCE | balanced | - | 12 | no |
| 529 | 11C7 | Skelgon | DARK | Zombie | 1700/1900 | **2250/2350** | STANDARD_REBALANCE | defender | - | 12 | no |
| 548 | 11DA | Great Mammoth of Goldfine | DARK | Zombie | 2200/1800 | **2450/2300** | STANDARD_REBALANCE | attacker | - | 12 | no |
| 556 | 11E2 | Empress Judge | EARTH | Warrior | 2100/1700 | **2400/2250** | STANDARD_REBALANCE | attacker | - | 3 | no |
| 578 | 11F8 | Rose Spectre of Dunn | DARK | Plant | 2000/1800 | **2400/2300** | STANDARD_REBALANCE | balanced | - | 11 | no |
| 602 | 1210 | Warrior of Tradition | EARTH | Warrior | 1900/1700 | **2350/2250** | STANDARD_REBALANCE | balanced | - | 11 | no |

### Level 6 Ritual Monsters (4)

| No. | ID | Name | Attr. | Type | ATK/DEF now | ATK/DEF new | Class | Reason | Fusion | Packs | In your list |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 354 | 1113 | Fiend's Mirror | DARK | Fiend | 2100/1800 | **2400/2300** | STANDARD_REBALANCE | attacker | - | 5R | no |
| 664 | 1263 | Performance of Sword | EARTH | Warrior | 1950/1850 | **2350/2300** | STANDARD_REBALANCE | balanced | - | 5R, 7, 15 | no |
| 665 | 1264 | Hungry Burger | DARK | Warrior | 2000/1850 | **2400/2300** | STANDARD_REBALANCE | balanced | - | 5R, 7, 15 | no |
| 681 | 1275 | Dokurorider | DARK | Zombie | 1900/1850 | **2350/2350** | STANDARD_REBALANCE | balanced | - | 5R | no |

### Slots used by our own cards

| No. | Original | Now |
|---|---|---|
| 400 | Cyber Soldier | Void Serpent |
| 406 | Giganto | Clockwork Owl |
| 473 | Flower Wolf | Ancient Verdant Dragon |
| 481 | Musician King | Celestial Radiance |

## 5. Questions for you

1. Should Fusion and Ritual Monsters follow the 2100-2500 rule too, or be a little stronger because they cost more cards?
2. Leave Jinzo, Dark Ruler Ha Des, Airknight Parshath, Guardian Sphinx and Catapult Turtle unchanged, as I recommend?
3. Leave Thunder Dragon unchanged, so that Witch of the Black Forest still finds it?
4. The Level 7 proposal uses 2400-2600. Should Level 5-6 then stop at 2300, with a few exceptions, so that a second Tribute stays worth it? I recommend yes.
