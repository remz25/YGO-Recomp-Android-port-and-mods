# Level 3 Monster ATK Database

**Status: in the game since 0.12.0 (stats only, no pack was changed). `cards/balance.toml` holds the values.** Every record below was read from the project's own ROM (European version). Original values are facts; proposed values are recommendations.

## Summary

|  | Monsters |
|---|---|
| Level 3 monsters in the ROM | 196 |
| of these Normal / Effect / Fusion | 138 / 53 / 5 |
| Slots our mod already uses for other cards (left out below) | 4 |
| **Reviewed** | 192 |
| **ATK change proposed** | 160 |
| **No change needed** | 6 |
| **Needs your decision or more thought** (no change proposed) | 26 |
| Normal and Effect Monsters already inside 1000-1700 today | 73 |
| DEF changes proposed | 0 |
| Double records in this ROM | 0 |

## 1. Rules used

* Normally 1000-1700 ATK, most at 1500-1600, 1700 very rare, weak ones may stay at 1000-1490.
* Effect Monsters follow the same range; unusual ones are flagged.
* DEF stays as it is.
* Name, Attribute, Type, Level and effect stay as they are.

How the new ATK was chosen for Normal Monsters: all ordinary ones were put in order of their original ATK, then DEF, and spread over your bands in that order, so the stronger of two monsters stays the stronger one or equal. Monsters with DEF 400 or more above ATK stay at 1000-1200. Effect Monsters were set one by one from what the effect does.

**A tension in the brief:** most of these monsters are already between 1000 and 1200, so "leave cards alone that are in range" and "most should have 1500-1600" cannot both be met. I followed the second. If you prefer fewer changes, tell me and I will only raise those below 1000.

## 2. ATK spread (Normal and Effect)

| ATK | Now | Proposed |
|---|---|---|
| 0-990 | 115 | 19 |
| 1000-1190 | 47 | 30 |
| 1200-1390 | 22 | 32 |
| 1400-1490 | 3 | 24 |
| 1500-1600 | 1 | 72 |
| 1610-1690 | 0 | 9 |
| 1700 | 0 | 2 |
| 1710-5000 | 1 | 1 |

The two at 1700 are Dragon Zombie and The Judgement Hand. Arsenal Bug is already at 2000 and is left for you.

## 3. Duplicates and Fusion materials

No two Level 3-6 records in this ROM share a name (only Dark Magician, Level 7, exists twice), so there are no alternate prints to keep in step.

Making a material stronger can make its Fusion pointless. With these values the best material would newly be at least as strong as the Fusion Monster:

| Fusion Monster | ATK | Material | ATK after |
|---|---|---|---|
| Karbonala Warrior | 1500 | M-Warrior #1 | 1500 |
| Barox | 1380 | Ryu-Kishin | 1500 |
| Fusionist | 900 | Mystical Sheep #2 | 1450 |
| Flame Ghost | 1000 | Dissolverock | 1500 |

The three remaining Level 3 Fusion Monsters (Fusionist, Flame Ghost, Dragoness the Wicked Knight) have 900-1200 ATK and would be weaker than their own materials; they need a decision (question 3).

## 4. Cards that need your decision

| Name | ATK/DEF | Why |
|---|---|---|
| Saggi the Dark Clown | 600/1500 | defensive specialist |
| Dragon Piper | 200/1800 | wall with a Dragon effect |
| Cocoon of Evolution | 0/2000 | moth equip/wall |
| Giant Soldier of Stone | 1300/2000 | defensive specialist |
| Hard Armor | 300/1200 | defensive specialist |
| Fusionist | 900/700 | Fusion/Ritual Monster: outside the Normal/Effect rule |
| Flame Ghost | 1000/800 | Fusion/Ritual Monster: outside the Normal/Effect rule |
| Ancient Tree of Enlightenment | 600/1500 | defensive specialist |
| Green Phantom King | 500/1600 | defensive specialist |
| Gorgon Egg | 300/1300 | defensive specialist |
| Dragoness the Wicked Knight | 1200/900 | Fusion/Ritual Monster: outside the Normal/Effect rule |
| Cyber Jar | 900/900 | board wipe + summons: raising it helps an already very strong card |
| Banisher of the Light | 100/2000 | wall |
| Karate Man | 1000/1000 | doubles its original ATK: 1000 means 2000 already |
| Ceremonial Bell | 0/1850 | wall |
| Morphing Jar #2 | 800/700 | powerful FLIP |
| Arsenal Bug | 2000/2000 | already above 1700 (2000/2000), halved without another Insect |
| Servant of Catabolism | 700/500 | attacks directly: every 100 ATK is direct damage |
| Spherous Lady | 400/1400 | defensive specialist |
| Hayabusa Knight | 1000/700 | attacks twice |
| Spirit of the Breeze | 0/1800 | Life Point engine, wants low ATK |
| Jowgen the Spiritualist | 200/1300 | lock effect |
| Fiber Jar | 500/500 | resets the whole game |
| Inaba White Rabbit | 700/500 | attacks directly |
| Dice Jar | 200/300 | dice damage effect |
| Spirit Reaper | 300/200 | cannot be destroyed in battle |

## 5. Packs

Facts: only 51 of 192 Level 3 monsters can be found in packs 1-5, the ones open from the start; pack 13 alone has 50 of them, pack 5 has none.

Recommendations (each is a one-for-one swap inside the same tier, so pack sizes and unlocks stay as they are):
* Bring some main-group monsters from pack 13 forward to packs 1-4, for example Dragon Statue (EARTH, 1600), Blue-Eyed Silver Zombie (DARK, 1500), Toad Master (WATER, 1550), Dokuroizo the Grim Reaper (DARK, 1500), Claw Reacher (DARK, 1500), Dark Shade (WIND, 1550), Akakieisu (DARK, 1500), Dorover (WATER, 1500), Twin Long Rods #1 (WATER, 1500), Solitude (EARTH, 1550). In exchange move Level 1-2 Normal Monsters that exist only in packs 1-5, for example Man Eater, Kagemusha of the Blue Flame, Meda Bat.
* Leave the strongest where they are. They are nearly all late already: Dragon Zombie 1700 (pack 18), The Judgement Hand 1700 (pack 13), Sonic Maid 1650 (pack 13), Stuffed Animal 1650 (pack 13), Kappa Avenger 1650 (pack 12), Oscillo Hero 1650 (pack 12), Yormungarde 1650 (pack 12), Darkworld Thorns 1650 (pack 2), Trakadon 1650 (pack 12), Gruesome Goo 1650 (pack 11), The All-Seeing White Tiger 1650 (pack 9).
* Only Darkworld Thorns (1650) sits in an early pack. That is a fair early find.

See [PACKS_OPPONENTS_AND_AI.md](PACKS_OPPONENTS_AND_AI.md) for how packs, unlocks and opponents' decks work.

## 6. Gameplay and AI

* **Early opponents get stronger.** Their decks are filled with weak Level 3 monsters. Average monster ATK in the deck: Bakura 994 to 994, Trusdale 858 to 981, Rex 1156 to 1346, Weevil 1026 to 1166, Bonz 1328 to 1528. The strongest ones hardly change (Kaiba 2035 to 2035, Yami Yugi 2178 to 2178); Arkana is an exception (1637 to 1787).
* **1500 is a cliff.** Sangan, the six recruiters and Backup Soldier work up to 1500 ATK. 45 monsters would pass it. Messenger of Peace and Bottomless Trap Hole start to work at 1500, so they get better. That is why the biggest group is set to exactly 1500.
* King Tiger Wanghu destroys monsters with 1400 or less and becomes weaker: 190 targets now, 99 after. Blast Juggler (1000 or less) goes from 144 to 44.
* **Against Level 4:** if Level 3 changes and Level 4 does not, many Level 3 monsters beat most Level 4 monsters. The two should be released together.

Recruiter targets of Level 3:

| Card | Attribute | Targets now | Targets after |
|---|---|---|---|
| Giant Rat | EARTH | 78 | 55 |
| UFO Turtle | FIRE | 4 | 4 |
| Shining Angel | LIGHT | 21 | 17 |
| Mother Grizzly | WATER | 27 | 18 |
| Flying Kamakiri #1 | WIND | 14 | 9 |
| Mystic Tomato | DARK | 43 | 39 |

## 7. Questions for you

1. Raise most Level 3 monsters to 1500-1600 as proposed, or only lift those below 1000?
2. Is exactly 1500 fine as the largest group, to keep Sangan and the recruiters useful?
3. Should the three weak Level 3 Fusion Monsters be raised to about 1700, above their materials?
4. Which of the cards in section 4 do you want changed at all?
5. Move Level 3 monsters forward into packs 1-4 as described?

## Records

**Columns.** `No.` is the card's place in this ROM's card list; `ID` is the game's internal ID (hex). `Packs`: R = the pack's rare tier. `Fusion`: monsters it is a material for.

### Level 3 Normal Monsters (136)

| No. | ID | Name | Attr. | Type | ATK now | ATK new | DEF now | DEF new | Class | Reason | Fusion | Packs |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 4 | 0FAA | Baby Dragon | WIND | Dragon | 1200 | **1600** | 700 | 700 | CHANGE | rank 92 of 110 by original strength; order kept | Thousand Dragon, Alligator's Sword Dragon | 4, 18 |
| 5 | 0FAB | Ryu-Kishin | DARK | Fiend | 1000 | **1500** | 500 | 500 | CHANGE | rank 58 of 110 by original strength; order kept | Barox | 14 |
| 28 | 0FC2 | Rock Ogre Grotto #1 | EARTH | Rock | 800 | **1200** | 1200 | 1200 | CHANGE | leans to defence: stays at the lower end | - | 3, 16 |
| 29 | 0FC3 | Mountain Warrior | EARTH | Beast-Warrior | 600 | **1000** | 1000 | 1000 | CHANGE | leans to defence: stays at the lower end | - | 14 |
| 34 | 0FC8 | Saggi the Dark Clown | DARK | Spellcaster | 600 | 600 | 1500 | 1500 | MANUAL | defensive specialist | - | 4, 18 |
| 45 | 0FD3 | Oscillo Hero #2 | LIGHT | Thunder | 1000 | **1500** | 500 | 500 | CHANGE | rank 59 of 110 by original strength; order kept | - | 18 |
| 47 | 0FD5 | Torike | EARTH | Beast | 1200 | **1600** | 600 | 600 | CHANGE | rank 91 of 110 by original strength; order kept | - | 14 |
| 59 | 0FE1 | Mammoth Graveyard | EARTH | Dinosaur | 1200 | **1600** | 800 | 800 | CHANGE | rank 93 of 110 by original strength; order kept | - | 1, 16 |
| 61 | 0FE3 | Wolf | EARTH | Beast | 1200 | **1600** | 800 | 800 | CHANGE | rank 94 of 110 by original strength; order kept | - | 14 |
| 65 | 0FE7 | Silver Fang | EARTH | Beast | 1200 | **1600** | 800 | 800 | CHANGE | rank 95 of 110 by original strength; order kept | Flower Wolf (recipe removed by our mod) | 1, 16 |
| 74 | 0FF0 | Giant Soldier of Stone | EARTH | Rock | 1300 | 1300 | 2000 | 2000 | MANUAL | defensive specialist | Mystical Sand | 2, 16 |
| 96 | 1007 | Dragon Zombie | DARK | Zombie | 1600 | **1700** | 0 | 0 | CHANGE | rank 110 of 110 by original strength; order kept | Great Mammoth of Goldfine | 18 |
| 98 | 100A | Battle Warrior | EARTH | Warrior | 700 | **1300** | 1000 | 1000 | CHANGE | rank 10 of 110 by original strength; order kept | Zombie Warrior (recipe removed by our mod) | 14 |
| 101 | 100D | Job-Change Mirror | DARK | Fiend | 800 | **1200** | 1300 | 1300 | CHANGE | leans to defence: stays at the lower end | - | 14 |
| 106 | 1012 | Graveyard and the Hand of Invitation | DARK | Zombie | 700 | **1300** | 900 | 900 | CHANGE | rank 7 of 110 by original strength; order kept | - | 14 |
| 108 | 1014 | Hero of the East | EARTH | Warrior | 1100 | **1600** | 1000 | 1000 | CHANGE | rank 87 of 110 by original strength; order kept | - | 14 |
| 111 | 1017 | Dark Gray | EARTH | Beast | 800 | **1400** | 900 | 900 | CHANGE | rank 18 of 110 by original strength; order kept | - | 1 |
| 114 | 101A | Nightmare Scorpion | EARTH | Insect | 900 | **1500** | 800 | 800 | CHANGE | rank 41 of 110 by original strength; order kept | - | 14 |
| 116 | 101C | Supporter in the Shadows | EARTH | Warrior | 1000 | **1500** | 1000 | 1000 | CHANGE | rank 69 of 110 by original strength; order kept | - | 14 |
| 127 | 1027 | Nemuriko | DARK | Spellcaster | 800 | **1300** | 700 | 700 | CHANGE | rank 13 of 110 by original strength; order kept | - | 1 |
| 130 | 102A | The 13th Grave | DARK | Zombie | 1200 | **1600** | 900 | 900 | CHANGE | rank 97 of 110 by original strength; order kept | - | 1R, 16 |
| 136 | 1030 | Dragon Statue | EARTH | Warrior | 1100 | **1600** | 900 | 900 | CHANGE | rank 85 of 110 by original strength; order kept | - | 13 |
| 137 | 1031 | Blue-Eyed Silver Zombie | DARK | Zombie | 900 | **1500** | 700 | 700 | CHANGE | rank 35 of 110 by original strength; order kept | - | 13 |
| 138 | 1032 | Toad Master | WATER | Aqua | 1000 | **1500** | 1000 | 1000 | CHANGE | rank 70 of 110 by original strength; order kept | - | 13 |
| 139 | 1033 | Spiked Snail | DARK | Insect | 700 | **1100** | 1300 | 1300 | CHANGE | leans to defence: stays at the lower end | - | 13 |
| 140 | 1034 | Flame Manipulator | FIRE | Spellcaster | 900 | **1500** | 1000 | 1000 | CHANGE | rank 48 of 110 by original strength; order kept | Flame Swordsman | 1, 16 |
| 141 | 1035 | Necrolancer the Timelord | DARK | Spellcaster | 800 | **1400** | 900 | 900 | CHANGE | rank 19 of 110 by original strength; order kept | - | 13 |
| 142 | 1036 | Djinn the Watcher of the Wind | WIND | Spellcaster | 700 | **1300** | 900 | 900 | CHANGE | rank 8 of 110 by original strength; order kept | - | 13 |
| 145 | 1039 | Monster Egg | EARTH | Warrior | 600 | **1200** | 900 | 900 | CHANGE | rank 1 of 110 by original strength; order kept | Charubin the Fire Knight (recipe removed by our mod) | 1 |
| 146 | 103A | The Shadow Who Controls the Dark | DARK | Fiend | 800 | **1400** | 700 | 700 | CHANGE | rank 14 of 110 by original strength; order kept | - | 13 |
| 151 | 103F | Dokuroizo the Grim Reaper | DARK | Zombie | 900 | **1500** | 1200 | 1200 | CHANGE | rank 51 of 110 by original strength; order kept | - | 13 |
| 153 | 1041 | Larvas | EARTH | Beast | 800 | **1400** | 1000 | 1000 | CHANGE | rank 22 of 110 by original strength; order kept | - | 2 |
| 154 | 1042 | Hard Armor | EARTH | Warrior | 300 | 300 | 1200 | 1200 | MANUAL | defensive specialist | - | 2 |
| 158 | 1046 | M-Warrior #1 | EARTH | Warrior | 1000 | **1500** | 500 | 500 | CHANGE | rank 60 of 110 by original strength; order kept | Karbonala Warrior | 2 |
| 159 | 1047 | M-Warrior #2 | EARTH | Warrior | 500 | **1000** | 1000 | 1000 | CHANGE | leans to defence: stays at the lower end | Karbonala Warrior | 2 |
| 163 | 104B | The Judgement Hand | EARTH | Warrior | 1400 | **1700** | 700 | 700 | CHANGE | rank 109 of 110 by original strength; order kept | - | 13 |
| 166 | 104F | Dark King of the Abyss | DARK | Fiend | 1200 | **1600** | 800 | 800 | CHANGE | rank 96 of 110 by original strength; order kept | - | 1R, 16 |
| 168 | 1052 | Armaill | EARTH | Warrior | 700 | **1100** | 1300 | 1300 | CHANGE | leans to defence: stays at the lower end | Dragoness the Wicked Knight | 2 |
| 169 | 1053 | Dark Prisoner | DARK | Fiend | 600 | **1000** | 1000 | 1000 | CHANGE | leans to defence: stays at the lower end | - | 13 |
| 171 | 1055 | Ancient Brain | DARK | Fiend | 1000 | **1500** | 700 | 700 | CHANGE | rank 62 of 110 by original strength; order kept | Skull Knight | 4 |
| 173 | 1057 | Monsturtle | WATER | Aqua | 800 | **1400** | 1000 | 1000 | CHANGE | rank 23 of 110 by original strength; order kept | - | 13 |
| 174 | 1058 | Claw Reacher | DARK | Fiend | 1000 | **1500** | 800 | 800 | CHANGE | rank 63 of 110 by original strength; order kept | - | 13 |
| 176 | 105A | Arlownay | EARTH | Plant | 800 | **1400** | 1000 | 1000 | CHANGE | rank 24 of 110 by original strength; order kept | - | 13 |
| 177 | 105B | Dark Shade | WIND | Fiend | 1000 | **1500** | 1000 | 1000 | CHANGE | rank 71 of 110 by original strength; order kept | - | 13 |
| 180 | 105E | Genin | LIGHT | Spellcaster | 600 | **1200** | 900 | 900 | CHANGE | rank 2 of 110 by original strength; order kept | - | 13 |
| 183 | 1061 | Gate Deeg | DARK | Beast | 700 | **1200** | 800 | 800 | CHANGE | rank 5 of 110 by original strength; order kept | - | 13 |
| 184 | 1062 | Synchar | EARTH | Beast | 800 | **1400** | 900 | 900 | CHANGE | rank 20 of 110 by original strength; order kept | - | 13 |
| 186 | 1064 | Akakieisu | DARK | Spellcaster | 1000 | **1500** | 800 | 800 | CHANGE | rank 64 of 110 by original strength; order kept | - | 13 |
| 201 | 1073 | Dorover | WATER | Aqua | 900 | **1500** | 800 | 800 | CHANGE | rank 42 of 110 by original strength; order kept | - | 13 |
| 202 | 1074 | Twin Long Rods #1 | WATER | Aqua | 900 | **1500** | 700 | 700 | CHANGE | rank 36 of 110 by original strength; order kept | - | 13 |
| 204 | 1076 | Petit Angel | LIGHT | Fairy | 600 | **1200** | 900 | 900 | CHANGE | rank 3 of 110 by original strength; order kept | Fusionist | 1 |
| 214 | 1080 | Two-Mouth Darkruler | EARTH | Dinosaur | 900 | **1500** | 700 | 700 | CHANGE | rank 37 of 110 by original strength; order kept | - | 1, 16 |
| 215 | 1081 | Solitude | EARTH | Beast-Warrior | 1050 | **1500** | 1000 | 1000 | CHANGE | rank 76 of 110 by original strength; order kept | - | 13 |
| 217 | 1083 | Kumootoko | EARTH | Insect | 700 | **1100** | 1400 | 1400 | CHANGE | leans to defence: stays at the lower end | - | 2 |
| 221 | 1088 | Skull Stalker | DARK | Warrior | 900 | **1500** | 800 | 800 | CHANGE | rank 43 of 110 by original strength; order kept | - | 13 |
| 223 | 108A | Wood Remains | DARK | Zombie | 1000 | **1500** | 900 | 900 | CHANGE | rank 66 of 110 by original strength; order kept | - | 13 |
| 226 | 108D | Wood Clown | EARTH | Warrior | 800 | **1200** | 1200 | 1200 | CHANGE | leans to defence: stays at the lower end | - | 13 |
| 234 | 1095 | Vishwar Randi | DARK | Warrior | 900 | **1500** | 700 | 700 | CHANGE | rank 38 of 110 by original strength; order kept | - | 13 |
| 235 | 1096 | The Drdek | DARK | Fiend | 700 | **1300** | 800 | 800 | CHANGE | rank 6 of 110 by original strength; order kept | - | 13 |
| 238 | 1099 | Water Element | WATER | Aqua | 900 | **1500** | 700 | 700 | CHANGE | rank 39 of 110 by original strength; order kept | - | 13 |
| 239 | 109A | Dissolverock | EARTH | Rock | 900 | **1500** | 1000 | 1000 | CHANGE | rank 49 of 110 by original strength; order kept | Flame Ghost | 1 |
| 242 | 109D | Root Water | WATER | Fish | 900 | **1500** | 800 | 800 | CHANGE | rank 44 of 110 by original strength; order kept | - | 1 |
| 245 | 10A0 | Hyo | WATER | Warrior | 800 | **1200** | 1200 | 1200 | CHANGE | leans to defence: stays at the lower end | - | 13 |
| 246 | 10A1 | Enchanting Mermaid | WATER | Fish | 1200 | **1600** | 900 | 900 | CHANGE | rank 98 of 110 by original strength; order kept | Rare Fish (recipe removed by our mod) | 2, 16 |
| 247 | 10A2 | Nekogal #1 | EARTH | Beast | 1100 | **1600** | 900 | 900 | CHANGE | rank 86 of 110 by original strength; order kept | - | 13 |
| 248 | 10A3 | Fairywitch | DARK | Spellcaster | 800 | **1400** | 1000 | 1000 | CHANGE | rank 25 of 110 by original strength; order kept | - | 13 |
| 251 | 10A7 | Stone Armadiller | EARTH | Rock | 800 | **1200** | 1200 | 1200 | CHANGE | leans to defence: stays at the lower end | - | 13 |
| 254 | 10AA | Lunar Queen Elzaim | LIGHT | Fairy | 750 | **1300** | 1100 | 1100 | CHANGE | rank 12 of 110 by original strength; order kept | - | 13 |
| 257 | 10AD | Rock Ogre Grotto #2 | EARTH | Rock | 700 | **1100** | 1400 | 1400 | CHANGE | leans to defence: stays at the lower end | - | 13 |
| 258 | 10AE | Wing Egg Elf | LIGHT | Fairy | 500 | **1000** | 1300 | 1300 | CHANGE | leans to defence: stays at the lower end | - | 13 |
| 259 | 10AF | The Furious Sea King | WATER | Aqua | 800 | **1400** | 700 | 700 | CHANGE | rank 15 of 110 by original strength; order kept | - | 1 |
| 261 | 10B1 | Unknown Warrior of Fiend | DARK | Warrior | 1000 | **1500** | 500 | 500 | CHANGE | rank 61 of 110 by original strength; order kept | - | 13 |
| 264 | 10B4 | Wetha | WATER | Aqua | 1000 | **1500** | 900 | 900 | CHANGE | rank 67 of 110 by original strength; order kept | - | 13 |
| 265 | 10B5 | Megirus Light | DARK | Fiend | 900 | **1500** | 600 | 600 | CHANGE | rank 34 of 110 by original strength; order kept | - | 13 |
| 267 | 10B7 | Ancient Tree of Enlightenment | EARTH | Plant | 600 | 600 | 1500 | 1500 | MANUAL | defensive specialist | - | 13 |
| 268 | 10B8 | Green Phantom King | EARTH | Plant | 500 | 500 | 1600 | 1600 | MANUAL | defensive specialist | - | 1 |
| 270 | 10BA | Ray & Temperature | LIGHT | Fairy | 1000 | **1500** | 1000 | 1000 | CHANGE | rank 72 of 110 by original strength; order kept | - | 1, 16 |
| 271 | 10BB | Gorgon Egg | DARK | Fiend | 300 | 300 | 1300 | 1300 | MANUAL | defensive specialist | - | 13 |
| 273 | 10BD | King Fog | DARK | Fiend | 1000 | **1500** | 900 | 900 | CHANGE | rank 68 of 110 by original strength; order kept | - | 1, 16 |
| 276 | 10C0 | Mystical Sheep #2 | EARTH | Beast | 800 | **1400** | 1000 | 1000 | CHANGE | rank 26 of 110 by original strength; order kept | Fusionist | 1 |
| 277 | 10C1 | Holograh | EARTH | Machine | 1100 | **1500** | 700 | 700 | CHANGE | rank 78 of 110 by original strength; order kept | - | 13 |
| 278 | 10C2 | Tao the Chanter | EARTH | Spellcaster | 1200 | **1600** | 900 | 900 | CHANGE | rank 99 of 110 by original strength; order kept | - | 13 |
| 288 | 10CD | Bio Plant | DARK | Fiend | 600 | **1000** | 1300 | 1300 | CHANGE | leans to defence: stays at the lower end | - | 13 |
| 289 | 10CE | One-Eyed Shield Dragon | WIND | Dragon | 700 | **1100** | 1300 | 1300 | CHANGE | leans to defence: stays at the lower end | Dragoness the Wicked Knight | 2 |
| 291 | 10D0 | Wicked Dragon with the Ersatz Head | WIND | Dragon | 900 | **1500** | 900 | 900 | CHANGE | rank 47 of 110 by original strength; order kept | - | 13 |
| 292 | 10D1 | Sonic Maid | EARTH | Warrior | 1200 | **1600** | 900 | 900 | CHANGE | rank 100 of 110 by original strength; order kept | Warrior of Tradition | 13 |
| 293 | 10D2 | Kurama | WIND | Winged Beast | 800 | **1400** | 800 | 800 | CHANGE | rank 16 of 110 by original strength; order kept | - | 1 |
| 343 | 1108 | Stuffed Animal | EARTH | Warrior | 1200 | **1600** | 900 | 900 | CHANGE | rank 101 of 110 by original strength; order kept | - | 13 |
| 348 | 110D | Three-Legged Zombies | DARK | Zombie | 1100 | **1500** | 800 | 800 | CHANGE | rank 81 of 110 by original strength; order kept | - | 13 |
| 401 | 1144 | Shovel Crusher | EARTH | Machine | 900 | **1500** | 1200 | 1200 | CHANGE | rank 52 of 110 by original strength; order kept | - | 12 |
| 417 | 1155 | Ice Water | WATER | Aqua | 1150 | **1600** | 900 | 900 | CHANGE | rank 89 of 110 by original strength; order kept | - | 12 |
| 418 | 1156 | Waterdragon Fairy | WATER | Aqua | 1100 | **1500** | 700 | 700 | CHANGE | rank 79 of 110 by original strength; order kept | - | 12 |
| 432 | 1164 | Aqua Snake | WATER | Aqua | 1050 | **1500** | 900 | 900 | CHANGE | rank 75 of 110 by original strength; order kept | - | 12 |
| 436 | 1168 | Kappa Avenger | WATER | Aqua | 1200 | **1600** | 900 | 900 | CHANGE | rank 102 of 110 by original strength; order kept | - | 12 |
| 437 | 1169 | Kanikabuto | WATER | Aqua | 650 | **1200** | 900 | 900 | CHANGE | rank 4 of 110 by original strength; order kept | - | 12 |
| 447 | 1173 | Bolt Penguin | WATER | Thunder | 1100 | **1500** | 800 | 800 | CHANGE | rank 82 of 110 by original strength; order kept | - | 12 |
| 463 | 1183 | Alinsection | EARTH | Insect | 950 | **1500** | 700 | 700 | CHANGE | rank 53 of 110 by original strength; order kept | - | 12 |
| 467 | 1187 | Burglar | EARTH | Beast | 850 | **1400** | 800 | 800 | CHANGE | rank 31 of 110 by original strength; order kept | - | 12 |
| 475 | 118F | Barrel Lily | EARTH | Plant | 1100 | **1500** | 600 | 600 | CHANGE | rank 77 of 110 by original strength; order kept | - | 12 |
| 488 | 119D | Turtle Raccoon | WATER | Aqua | 700 | **1300** | 900 | 900 | CHANGE | rank 9 of 110 by original strength; order kept | - | 12 |
| 490 | 119F | Prisman | LIGHT | Rock | 800 | **1400** | 1000 | 1000 | CHANGE | rank 27 of 110 by original strength; order kept | - | 12 |
| 514 | 11B8 | Eldeen | LIGHT | Spellcaster | 950 | **1500** | 1000 | 1000 | CHANGE | rank 55 of 110 by original strength; order kept | - | 12 |
| 522 | 11C0 | Niwatori | EARTH | Winged Beast | 900 | **1500** | 800 | 800 | CHANGE | rank 45 of 110 by original strength; order kept | Punished Eagle | 4 |
| 543 | 11D5 | Oscillo Hero | EARTH | Warrior | 1250 | **1600** | 700 | 700 | CHANGE | rank 105 of 110 by original strength; order kept | - | 12 |
| 550 | 11DC | Yormungarde | EARTH | Reptile | 1200 | **1600** | 900 | 900 | CHANGE | rank 103 of 110 by original strength; order kept | - | 12 |
| 551 | 11DD | Darkworld Thorns | EARTH | Plant | 1200 | **1600** | 900 | 900 | CHANGE | rank 104 of 110 by original strength; order kept | Flower Wolf (recipe removed by our mod) | 2 |
| 552 | 11DE | Anthrosaurus | EARTH | Dinosaur | 1000 | **1500** | 850 | 850 | CHANGE | rank 65 of 110 by original strength; order kept | - | 12 |
| 553 | 11DF | Drooling Lizard | EARTH | Reptile | 900 | **1500** | 800 | 800 | CHANGE | rank 46 of 110 by original strength; order kept | - | 2 |
| 554 | 11E0 | Trakadon | EARTH | Dinosaur | 1300 | **1600** | 800 | 800 | CHANGE | rank 108 of 110 by original strength; order kept | Pragtical | 12 |
| 557 | 11E3 | Little D | EARTH | Dinosaur | 1100 | **1500** | 700 | 700 | CHANGE | rank 80 of 110 by original strength; order kept | - | 12 |
| 560 | 11E6 | Giant Scorpion of the Tundra | EARTH | Insect | 1100 | **1600** | 1000 | 1000 | CHANGE | rank 88 of 110 by original strength; order kept | - | 11 |
| 568 | 11EE | Binding Chain | LIGHT | Fairy | 1000 | **1500** | 1100 | 1100 | CHANGE | rank 74 of 110 by original strength; order kept | - | 11 |
| 569 | 11EF | Mechanical Snail | DARK | Machine | 800 | **1400** | 1000 | 1000 | CHANGE | rank 28 of 110 by original strength; order kept | - | 6 |
| 572 | 11F2 | Living Vase | EARTH | Plant | 900 | **1500** | 1100 | 1100 | CHANGE | rank 50 of 110 by original strength; order kept | - | 11 |
| 574 | 11F4 | Beaked Snake | EARTH | Reptile | 800 | **1400** | 900 | 900 | CHANGE | rank 21 of 110 by original strength; order kept | - | 11 |
| 576 | 11F6 | Muse-A | LIGHT | Fairy | 850 | **1500** | 900 | 900 | CHANGE | rank 32 of 110 by original strength; order kept | - | 11 |
| 585 | 11FF | Tenderness | LIGHT | Fairy | 700 | **1100** | 1400 | 1400 | CHANGE | leans to defence: stays at the lower end | - | 11 |
| 588 | 1202 | Obese Marmot of Nefariousness | EARTH | Beast | 750 | **1300** | 800 | 800 | CHANGE | rank 11 of 110 by original strength; order kept | - | 11 |
| 589 | 1203 | Liquid Beast | WATER | Aqua | 950 | **1500** | 800 | 800 | CHANGE | rank 54 of 110 by original strength; order kept | - | 6 |
| 590 | 1204 | Twin Long Rods #2 | WATER | Aqua | 850 | **1400** | 700 | 700 | CHANGE | rank 30 of 110 by original strength; order kept | - | 7 |
| 596 | 120A | Lady of Faith | LIGHT | Spellcaster | 1100 | **1500** | 800 | 800 | CHANGE | rank 83 of 110 by original strength; order kept | Musician King (recipe removed by our mod) | 4, 18 |
| 613 | 121B | Armored Rat | EARTH | Beast | 950 | **1500** | 1100 | 1100 | CHANGE | rank 56 of 110 by original strength; order kept | - | 11 |
| 624 | 1226 | Acid Crawler | EARTH | Insect | 900 | **1500** | 700 | 700 | CHANGE | rank 40 of 110 by original strength; order kept | - | 11 |
| 630 | 122C | Gruesome Goo | WATER | Aqua | 1300 | **1600** | 700 | 700 | CHANGE | rank 107 of 110 by original strength; order kept | Man-eating Black Shark | 11 |
| 703 | 1297 | Swordsman of Landstar | EARTH | Warrior | 500 | **1000** | 1200 | 1200 | CHANGE | leans to defence: stays at the lower end | - | 10, 17 |
| 868 | 1372 | Dark Bat | WIND | Winged Beast | 1000 | **1500** | 1000 | 1000 | CHANGE | rank 73 of 110 by original strength; order kept | - | 9 |
| 909 | 13B6 | Boneheimer | WATER | Aqua | 850 | **1400** | 400 | 400 | CHANGE | rank 29 of 110 by original strength; order kept | - | 11 |
| 918 | 13D0 | Robolady | EARTH | Machine | 450 | **1000** | 900 | 900 | CHANGE | leans to defence: stays at the lower end | - | 13 |
| 919 | 13D1 | Roboyarou | EARTH | Machine | 900 | **1500** | 450 | 450 | CHANGE | rank 33 of 110 by original strength; order kept | - | 13 |
| 920 | 13D7 | Lightning Conger | WATER | Thunder | 350 | **1000** | 750 | 750 | CHANGE | leans to defence: stays at the lower end | - | 11 |
| 921 | 13DE | Spherous Lady | EARTH | Rock | 400 | 400 | 1400 | 1400 | MANUAL | defensive specialist | - | 11 |
| 963 | 1418 | The All-Seeing White Tiger | WIND | Beast | 1300 | **1600** | 500 | 500 | CHANGE | rank 106 of 110 by original strength; order kept | - | 9 |
| 967 | 141C | Science Soldier | DARK | Warrior | 800 | **1400** | 800 | 800 | CHANGE | rank 17 of 110 by original strength; order kept | - | 9 |
| 969 | 141E | Dokuroyaiba | FIRE | Fiend | 1000 | **1500** | 400 | 400 | CHANGE | rank 57 of 110 by original strength; order kept | - | 9 |
| 989 | 1456 | Bio-Mage | LIGHT | Fairy | 1150 | **1600** | 1000 | 1000 | CHANGE | rank 90 of 110 by original strength; order kept | - | 10 |
| 1060 | 14D9 | Lizard Soldier | WIND | Dragon | 1100 | **1500** | 800 | 800 | CHANGE | rank 84 of 110 by original strength; order kept | - | 12 |

### Level 3 Effect Monsters (53)

| No. | ID | Name | Attr. | Type | ATK now | ATK new | DEF now | DEF new | Class | Reason | Fusion | Packs |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 21 | 0FBB | Exodia the Forbidden One | DARK | Spellcaster | 1000 | 1000 | 1000 | 1000 | KEEP | win condition, stats irrelevant | - | 2R, 16R |
| 23 | 0FBD | The Wicked Worm Beast | EARTH | Beast | 1400 | **1600** | 700 | 700 | CHANGE | returns to hand every turn: a drawback | - | 18 |
| 40 | 0FCE | Dragon Piper | FIRE | Pyro | 200 | 200 | 1800 | 1800 | MANUAL | wall with a Dragon effect | - | 4, 18 |
| 48 | 0FD6 | Sangan | DARK | Fiend | 1000 | 1000 | 600 | 600 | KEEP | search effect is its strength | - | 4R, 18R |
| 72 | 0FEE | Cocoon of Evolution | EARTH | Insect | 0 | 0 | 2000 | 2000 | MANUAL | moth equip/wall | - | 3R, 16R |
| 112 | 1018 | White Magical Hat | LIGHT | Spellcaster | 1000 | **1200** | 700 | 700 | CHANGE | hand discard: stays modest | - | 3R, 16R |
| 118 | 101E | Dream Clown | EARTH | Warrior | 1200 | 1200 | 900 | 900 | KEEP | repeatable removal | Bickuribox | 4, 18 |
| 160 | 1048 | Tainted Wisdom | DARK | Fiend | 1250 | **1500** | 800 | 800 | CHANGE | effect gives almost nothing | Skull Knight | 4, 18 |
| 195 | 106D | Penguin Knight | WATER | Aqua | 900 | **1500** | 800 | 800 | CHANGE | effect rarely matters | - | 6, 15 |
| 230 | 1091 | Wodan the Resident of the Forest | EARTH | Warrior | 900 | **1200** | 1200 | 1200 | CHANGE | grows with Plants | - | 18 |
| 256 | 10AC | The Little Swordsman of Aile | WATER | Warrior | 800 | **1200** | 1300 | 1300 | CHANGE | gains 700 for a Tribute | - | 4, 18 |
| 260 | 10B0 | Princess of Tsurugi | WIND | Warrior | 900 | **1200** | 700 | 700 | CHANGE | burn FLIP: stays modest | - | 4R, 18R |
| 263 | 10B3 | Versago the Destroyer | DARK | Fiend | 1100 | **1400** | 900 | 900 | CHANGE | Fusion substitute | - | 18 |
| 404 | 1147 | Blast Juggler | FIRE | Machine | 800 | **1200** | 900 | 900 | CHANGE | its targets (ATK 1000 or less) become rare | Cyber Saurus | 3R, 16 |
| 449 | 1175 | Electric Snake | LIGHT | Thunder | 800 | **1400** | 900 | 900 | CHANGE | effect rarely matters | - | 6, 15 |
| 464 | 1184 | Insect Soldiers of the Sky | WIND | Insect | 1000 | **1300** | 800 | 800 | CHANGE | +1000 against WIND = 2300 | - | 4, 18 |
| 465 | 1185 | Cockroach Knight | EARTH | Insect | 800 | **1200** | 900 | 900 | CHANGE | comes back every time: stays modest | - | 18 |
| 518 | 11BC | Minar | EARTH | Insect | 850 | **1400** | 750 | 750 | CHANGE | effect rarely matters | - | 6, 15 |
| 537 | 11CF | Mushroom Man #2 | EARTH | Warrior | 1250 | **1600** | 800 | 800 | CHANGE | costs its owner 300 LP a turn | - | 4, 18 |
| 564 | 11EA | Patrol Robo | EARTH | Machine | 1100 | **1400** | 900 | 900 | CHANGE | information only | - | 18 |
| 570 | 11F0 | Greenkappa | DARK | Warrior | 650 | **1000** | 900 | 900 | CHANGE | destroys 2 Set cards: low end | - | 18 |
| 594 | 1208 | Electric Lizard | EARTH | Thunder | 850 | **1200** | 800 | 800 | CHANGE | slows attackers | - | 3, 16 |
| 626 | 1228 | Mystical Sheep #1 | EARTH | Beast | 1150 | **1400** | 900 | 900 | CHANGE | Fusion substitute | - | 18 |
| 807 | 1331 | Cyber Jar | DARK | Rock | 900 | 900 | 900 | 900 | MANUAL | board wipe + summons: raising it helps an already very strong card | - | 7, 15R |
| 808 | 1332 | Banisher of the Light | LIGHT | Fairy | 100 | 100 | 2000 | 2000 | MANUAL | wall | - | 7R, 15R |
| 813 | 1337 | Karate Man | EARTH | Warrior | 1000 | 1000 | 1000 | 1000 | MANUAL | doubles its original ATK: 1000 means 2000 already | - | 7, 15R |
| 822 | 1340 | Ceremonial Bell | LIGHT | Spellcaster | 0 | 0 | 1850 | 1850 | MANUAL | wall | - | 7, 15 |
| 859 | 1369 | Morphing Jar #2 | EARTH | Rock | 800 | 800 | 700 | 700 | MANUAL | powerful FLIP | - | 8, 15 |
| 860 | 136A | Bubonic Vermin | EARTH | Beast | 900 | **1000** | 600 | 600 | CHANGE | brings its own copies | - | 9, 17 |
| 903 | 13A9 | Arsenal Bug | EARTH | Insect | 2000 | 2000 | 2000 | 2000 | MANUAL | already above 1700 (2000/2000), halved without another Insect | - | 14, 19 |
| 908 | 13B3 | Servant of Catabolism | LIGHT | Aqua | 700 | 700 | 500 | 500 | MANUAL | attacks directly: every 100 ATK is direct damage | - | 14, 19 |
| 956 | 1411 | Hayabusa Knight | EARTH | Warrior | 1000 | 1000 | 700 | 700 | MANUAL | attacks twice | - | 9, 17R |
| 958 | 1413 | 4-Starred Ladybug of Doom | WIND | Insect | 800 | **1000** | 1200 | 1200 | CHANGE | wipes Level 4 monsters: low end | - | 9, 17 |
| 960 | 1415 | Red-Moon Baby | DARK | Zombie | 700 | **1200** | 1000 | 1000 | CHANGE | has to win battles to work | - | 9, 17 |
| 983 | 1450 | Spirit of the Breeze | WIND | Fairy | 0 | 0 | 1800 | 1800 | MANUAL | Life Point engine, wants low ATK | - | 10, 17 |
| 985 | 1452 | Fairy Guardian | WIND | Fairy | 1000 | **1300** | 1000 | 1000 | CHANGE | one-time Spell recovery | - | 10, 17 |
| 1011 | 147F | Jowgen the Spiritualist | LIGHT | Spellcaster | 200 | 200 | 1300 | 1300 | MANUAL | lock effect | - | 11, 17R |
| 1013 | 1481 | Summoner of Illusions | LIGHT | Spellcaster | 800 | **1000** | 900 | 900 | CHANGE | brings out Fusion Monsters: low end | - | 11, 17 |
| 1020 | 1488 | Gilasaurus | EARTH | Dinosaur | 1400 | 1400 | 400 | 400 | KEEP | free Special Summon | - | 11, 17 |
| 1023 | 148C | Maryokutai | WATER | Aqua | 900 | **1300** | 900 | 900 | CHANGE | defensive counter effect | The Last Warrior from Another Planet | 11, 17 |
| 1045 | 14BA | Skull Knight #2 | DARK | Fiend | 1000 | **1300** | 1200 | 1200 | CHANGE | Tribute helper | - | 12, 19 |
| 1070 | 14FB | Fiber Jar | EARTH | Plant | 500 | 500 | 500 | 500 | MANUAL | resets the whole game | - | 13, 19R |
| 1071 | 14FE | Inaba White Rabbit | EARTH | Beast | 700 | 700 | 500 | 500 | MANUAL | attacks directly | - | 13, 19 |
| 1086 | 1523 | Gora Turtle | WATER | Aqua | 1100 | 1100 | 1100 | 1100 | KEEP | stops ATK 1900+ | - | 14, 19 |
| 1091 | 152A | Swarm of Scarabs | DARK | Insect | 500 | **1000** | 1000 | 1000 | CHANGE | repeatable removal: low end | - | 14, 19 |
| 1092 | 152B | Swarm of Locusts | DARK | Insect | 1000 | 1000 | 500 | 500 | KEEP | repeatable removal | - | 14, 19 |
| 1097 | 1530 | Dice Jar | LIGHT | Rock | 200 | 200 | 300 | 300 | MANUAL | dice damage effect | - | 14, 19 |
| 1100 | 1533 | Des Lacooda | EARTH | Zombie | 500 | **1000** | 600 | 600 | CHANGE | repeatable draw: low end | - | 14 |
| 1101 | 1535 | Cobraman Sakuzy | EARTH | Reptile | 800 | **1000** | 1400 | 1400 | CHANGE | repeatable FLIP: low end | - | 14R, 19 |
| 1118 | 1586 | Gravekeeper's Curse | DARK | Spellcaster | 800 | **1000** | 800 | 800 | CHANGE | 500 damage on arrival: low end | - | 16 |
| 1121 | 1589 | Gravekeeper's Vassal | DARK | Spellcaster | 700 | **1000** | 500 | 500 | CHANGE | damage counted as effect damage | - | 16 |
| 1122 | 1591 | Yomi Ship | WATER | Aqua | 800 | **1000** | 1400 | 1400 | CHANGE | takes its attacker along: low end | - | 17 |
| 1123 | 1596 | Spirit Reaper | DARK | Zombie | 300 | 300 | 200 | 200 | MANUAL | cannot be destroyed in battle | Reaper on the Nightmare | 17 |

### Level 3 Fusion Monsters (3)

| No. | ID | Name | Attr. | Type | ATK now | ATK new | DEF now | DEF new | Class | Reason | Fusion | Packs |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 185 | 1063 | Fusionist | EARTH | Beast | 900 | 900 | 700 | 700 | MANUAL | Fusion/Ritual Monster: outside the Normal/Effect rule | Rare Fish (recipe removed by our mod) | 1 |
| 211 | 107D | Flame Ghost | DARK | Zombie | 1000 | 1000 | 800 | 800 | MANUAL | Fusion/Ritual Monster: outside the Normal/Effect rule | - | 1 |
| 287 | 10CC | Dragoness the Wicked Knight | WIND | Warrior | 1200 | 1200 | 900 | 900 | MANUAL | Fusion/Ritual Monster: outside the Normal/Effect rule | - | 2 |

### Slots used by our own cards

Not reviewed: the player sees our card, not the original.

| No. | Original | Now |
|---|---|---|
| 30 | Zombie Warrior | Abyssal Overlord |
| 95 | Armored Zombie | Arcane Suppression |
| 131 | Charubin the Fire Knight | Crimson Flame Emperor |
| 523 | Corroding Shark | Crimson Avenger |
