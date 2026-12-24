# Level 4 Monster ATK Review

**Status: in the game since 0.12.0 (stats only, no pack was changed). `cards/balance.toml` holds the values.** Every record below was read from the project's own ROM (European version). Original values are facts; proposed values are recommendations.

## Summary

|  | Monsters |
|---|---|
| Level 4 monsters in the ROM | 259 |
| of these Normal / Effect / Fusion | 182 / 72 / 5 |
| Slots our mod already uses for other cards (left out below) | 8 |
| **Reviewed** | 251 |
| **ATK change proposed** | 142 |
| **No change needed** | 47 |
| **Needs your decision or more thought** (no change proposed) | 62 |
| Normal and Effect Monsters already inside 1600-1900 today | 55 |
| DEF changes proposed | 0 |
| Double records in this ROM | 0 |

## 1. Rules used

* Normally 1600-1900 ATK, with variety.
* 1900 is for late rewards; useful 1600-1800 monsters stay available early.
* DEF stays as it is. Defensive and unusual monsters are flagged, not changed.
* Name, Attribute, Type, Level and effect stay as they are.

**The reference file is missing.** `LEVEL_4_MONSTER_ATK_DATABASE.md` was not among the files you uploaded (only the Level 5-6 file arrived). So I could check the ROM completely, but could not compare it with your list or with the changes proposed there. The ATK values below are my own proposal from your rules. If you send the file I will add the comparison.

How the new ATK was chosen for Normal Monsters: those below 1600 go to 1600-1690, higher for a higher original ATK and a lower DEF. Those already at 1600-1690 with DEF below 1500 go to 1700 so that they keep their lead. 1700-1900 stays. Effect Monsters stay unless the effect is weak.

## 2. ATK spread (Normal and Effect)

| ATK | Now | Proposed |
|---|---|---|
| 0-1590 | 182 | 54 |
| 1600-1650 | 25 | 108 |
| 1660-1690 | 0 | 30 |
| 1700-1790 | 14 | 29 |
| 1800-1890 | 11 | 10 |
| 1900 | 5 | 6 |
| 1910-5000 | 11 | 11 |

## 3. The cards you named

| Card | In the ROM | Pack | Recommendation |
|---|---|---|---|
| Gemini Elf | 1900/900 | 18, rare tier | keep; it is already a late reward |
| Vorse Raider | 1900/1200 | 12, rare tier | keep ATK; move to the rare tier of pack 16 or later if you want it to be a late reward |
| Mechanicalchaser | 1850/800 | 18, common tier | 1900 is fine, but then move it to the rare tier of pack 18 |

## 4. Duplicates and Fusion materials

No two Level 3-6 records in this ROM share a name (only Dark Magician, Level 7, exists twice), so there are no alternate prints to keep in step.

Fusion Monsters whose best material would newly be at least as strong:

| Fusion Monster | ATK | Material | ATK after |
|---|---|---|---|
| Barox | 1380 | Frenzied Panda | 1640 |

## 5. Cards that need your decision

| Name | ATK/DEF | Kind | Why |
|---|---|---|---|
| Mystical Elf | 800/2000 | Normal | defensive specialist |
| Karbonala Warrior | 1500/1200 | Fusion | Fusion Monster: compare with its materials |
| Goddess with the Third Eye | 1200/1000 | Effect | below 1600 on purpose: the effect is the point |
| Kamionwizard | 1300/1100 | Fusion | Fusion Monster: compare with its materials |
| Sleeping Lion | 700/1700 | Normal | defensive specialist |
| Temple of Skulls | 900/1300 | Normal | defensive specialist |
| Darkfire Dragon | 1500/1250 | Fusion | Fusion Monster: compare with its materials |
| Spirit of the Harp | 800/2000 | Normal | defensive specialist |
| Aqua Madoor | 1200/2000 | Normal | defensive specialist |
| Masked Sorcerer | 900/1400 | Effect | below 1600 on purpose: the effect is the point |
| Prevent Rat | 500/2000 | Normal | defensive specialist |
| Beastking of the Swamps | 1000/1100 | Effect | below 1600 on purpose: the effect is the point |
| Protector of the Throne | 800/1500 | Normal | defensive specialist |
| Jirai Gumo | 2200/100 | Effect | above 1900, paid for by a drawback |
| Toon Alligator | 800/1600 | Normal | defensive specialist |
| Blocker | 850/1800 | Normal | defensive specialist |
| Golgoil | 900/1600 | Normal | defensive specialist |
| Cannon Soldier | 1400/1300 | Effect | below 1600 on purpose: the effect is the point |
| Dark Elf | 2000/800 | Effect | above 1900, paid for by a drawback |
| Witch of the Black Forest | 1100/1200 | Effect | below 1600 on purpose: the effect is the point |
| Armored Starfish | 850/1400 | Normal | defensive specialist |
| Hourglass of Courage | 1100/1200 | Effect | below 1600 on purpose: the effect is the point |
| Invader of the Throne | 1350/1700 | Effect | below 1600 on purpose: the effect is the point |
| Toon Mermaid | 1400/1500 | Effect | below 1600 on purpose: the effect is the point |
| Alpha The Magnet Warrior | 1400/1700 | Normal | defensive specialist |
| Panther Warrior | 2000/1600 | Effect | above 1900, paid for by a drawback |
| Big Shield Gardna | 100/2600 | Effect | below 1600 on purpose: the effect is the point |
| Gamma The Magnet Warrior | 1500/1800 | Normal | defensive specialist |
| Flash Assailant | 2000/2000 | Effect | above 1900, paid for by a drawback |
| Boar Soldier | 2000/500 | Effect | above 1900, paid for by a drawback |
| Oni Tank T-34 | 1400/1700 | Normal | defensive specialist |
| Kryuel | 1000/1700 | Effect | below 1600 on purpose: the effect is the point |
| Maiden of The Aqua | 700/2000 | Effect | below 1600 on purpose: the effect is the point |
| Robotic Knight | 1600/1800 | Normal | defensive specialist |
| Humanoid Slime | 800/2000 | Normal | defensive specialist |
| Revival Jam | 1500/500 | Effect | below 1600 on purpose: the effect is the point |
| Flying Fish | 800/500 | Normal | very low on purpose (support card target) |
| Shining Abyss | 1600/1800 | Normal | defensive specialist |
| Nuvia the Wicked | 2000/800 | Effect | above 1900, paid for by a drawback |
| Goblin Attack Force | 2300/0 | Effect | above 1900, paid for by a drawback |
| Island Turtle | 1100/2000 | Normal | defensive specialist |
| The Unfriendly Amazon | 2000/1000 | Effect | above 1900, paid for by a drawback |
| Fire Princess | 1300/1500 | Effect | below 1600 on purpose: the effect is the point |
| Fire Sorcerer | 1000/1500 | Effect | below 1600 on purpose: the effect is the point |
| Cure Mermaid | 1500/800 | Effect | below 1600 on purpose: the effect is the point |
| The Forgiving Maiden | 850/2000 | Effect | below 1600 on purpose: the effect is the point |
| The Gross Ghost of Fled Dreams | 1300/1800 | Normal | defensive specialist |
| Headless Knight | 1450/1700 | Normal | defensive specialist |
| Earthbound Spirit | 500/2000 | Normal | defensive specialist |
| Zombyra the Dark | 2100/500 | Effect | above 1900, paid for by a drawback |
| Tornado Bird | 1100/1000 | Effect | below 1600 on purpose: the effect is the point |
| Throwstone Unit | 900/2000 | Effect | below 1600 on purpose: the effect is the point |
| Exiled Force | 1000/1000 | Effect | below 1600 on purpose: the effect is the point |
| The Dragon dwelling in the Cave | 1300/2000 | Normal | defensive specialist |
| Cave Dragon | 2000/100 | Effect | above 1900, paid for by a drawback |
| Susa Soldier | 2000/1600 | Effect | above 1900, paid for by a drawback |
| Fushi No Tori | 1200/0 | Effect | below 1600 on purpose: the effect is the point |
| Poison Mummy | 1000/1800 | Effect | below 1600 on purpose: the effect is the point |
| Don Zaloog | 1400/1500 | Effect | below 1600 on purpose: the effect is the point |
| Newdoria | 1200/800 | Effect | below 1600 on purpose: the effect is the point |
| Inpachi | 1600/1900 | Normal | defensive specialist |
| Gravekeeper's Guard | 1000/1900 | Effect | below 1600 on purpose: the effect is the point |

## 6. Packs and progression

All Level 4 monsters that would have 1800 ATK or more, and where they are today:

| Name | Kind | ATK | Packs |
|---|---|---|---|
| La Jinn the Mystical Genie of the Lamp | Normal | 1800 | 3R |
| Jirai Gumo | Effect | 2200 | 4, 18 |
| Dark Elf | Effect | 2000 | 4, 18 |
| 7 Colored Fish | Normal | 1800 | 4, 18 |
| The Bistro Butcher | Effect | 1800 | 4, 18 |
| Flash Assailant | Effect | 2000 | 7, 15 |
| Boar Soldier | Effect | 2000 | 7, 15 |
| Dunames Dark Witch | Normal | 1800 | 7R |
| Dark Zebra | Effect | 1800 | 7, 15 |
| Panther Warrior | Effect | 2000 | 8 |
| Harpie's Brother | Normal | 1800 | 8, 15 |
| Goblin Attack Force | Effect | 2300 | 9, 17R |
| Nuvia the Wicked | Effect | 2000 | 10R, 17R |
| The Unfriendly Amazon | Effect | 2000 | 10, 17 |
| Hysteric Fairy | Effect | 1800 | 10, 17 |
| Zombyra the Dark | Effect | 2100 | 11R, 17R |
| Kycoo the Ghost Destroyer | Effect | 1800 | 11, 17R |
| Cave Dragon | Effect | 2000 | 12, 19 |
| Vorse Raider | Normal | 1900 | 12R |
| Spear Dragon | Effect | 1900 | 12R, 19R |
| Opticlops | Normal | 1800 | 12R, 19 |
| Susa Soldier | Effect | 2000 | 13R, 19R |
| Thunder Nyan Nyan | Effect | 1900 | 13R, 19R |
| Slate Warrior | Effect | 1900 | 13R |
| Mechanicalchaser | Normal | 1900 | 18 |
| Gemini Elf | Normal | 1900 | 18R |
| Giant Red Seasnake | Normal | 1800 | 18 |

Recommended structure, using the packs that exist:

| Stage | Packs | Level 4 content |
|---|---|---|
| Early (open from the start) | 1-5 | 1600-1700, with one exception: La Jinn (1800), rare tier of pack 3 |
| Middle (10 wins against opponents 6-14) | 6-14 | 1700-1800 |
| Late (10 wins against opponents 15-19) | 15-19 | 1800-1900 |
| Reward | rare tier of 16-19 | Gemini Elf, Vorse Raider, Mechanicalchaser, Slate Warrior |

Concrete moves I recommend:
* 7 Colored Fish (1800), The Bistro Butcher (1800), Dark Elf (2000) and Jirai Gumo (2200) are commons in pack 4. All four are also in pack 18. Take them out of pack 4 and put in Tiger Axe (1640), Lord of the Lamp (1650), The Statue of Easter Island (1620), Takuhee (1660), which today exist only in pack 18.
* Vorse Raider and Slate Warrior: from packs 12 and 13 to the rare tier of packs 16-19, swapped one for one.

See [PACKS_OPPONENTS_AND_AI.md](PACKS_OPPONENTS_AND_AI.md) for how packs, unlocks and opponents' decks work.

## 7. Gameplay and AI

* **Difficulty:** Level 4 alone changes little for the first ten opponents, whose decks hold few of them. Average monster ATK in the deck: Tea 775 to 775, Rex 1156 to 1191, Mai 1582 to 1663, Umbra & Lumis 1598 to 1655, Strings 1572 to 1648, Ishizu 1325 to 1378, Shadi 1639 to 1693.
* **1500 is a cliff:** 124 monsters pass 1500 and can no longer be found by Sangan, the recruiters or Backup Soldier. That is the largest side effect of a 1600 floor. Messenger of Peace and Bottomless Trap Hole then work against nearly every Level 4 monster.
* King Tiger Wanghu (1400 or less): 149 Level 4 targets now, 51 after.
* Gora Turtle stops 1900 and more: only Mechanicalchaser is added.
* Decks have more real choices, but the old mid-size monsters (Axe Raider, Battle Ox) lose their special place.

Recruiter targets of Level 4:

| Card | Attribute | Targets now | Targets after |
|---|---|---|---|
| Giant Rat | EARTH | 65 | 16 |
| UFO Turtle | FIRE | 8 | 4 |
| Shining Angel | LIGHT | 15 | 7 |
| Mother Grizzly | WATER | 31 | 11 |
| Flying Kamakiri #1 | WIND | 18 | 5 |
| Mystic Tomato | DARK | 41 | 11 |

## 8. Questions for you

1. Can you send `LEVEL_4_MONSTER_ATK_DATABASE.md`?
2. Accept that a 1600 floor takes most Level 4 monsters out of reach of Sangan and the recruiters, or raise the limit of those cards (for example to 1700) at the same time?
3. Mechanicalchaser to 1900 and into the rare tier of pack 18?
4. The four swaps between packs 4 and 18, and the two moves to later packs?
5. Which cards in section 5 should change?

## Records

**Columns.** `No.` is the card's place in this ROM's card list; `ID` is the game's internal ID (hex). `Packs`: R = the pack's rare tier. `Fusion`: monsters it is a material for.

### Level 4 Normal Monsters (176)

| No. | ID | Name | Attr. | Type | ATK now | ATK new | DEF now | DEF new | Class | Reason | Fusion | Packs |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2 | 0FA8 | Mystical Elf | LIGHT | Spellcaster | 800 | 800 | 2000 | 2000 | MANUAL | defensive specialist | Kamionwizard | 2R, 16 |
| 3 | 0FA9 | Hitotsu-Me Giant | EARTH | Beast-Warrior | 1200 | **1640** | 1000 | 1000 | CHANGE | to the 1600 floor; spread by original ATK and low DEF | - | 1, 16 |
| 6 | 0FAC | Feral Imp | DARK | Fiend | 1300 | **1640** | 1400 | 1400 | CHANGE | to the 1600 floor; spread by original ATK and low DEF | Rose Spectre of Dunn | 3, 16 |
| 7 | 0FAD | Winged Dragon, Guardian of the Fortress #1 | WIND | Dragon | 1400 | **1650** | 1200 | 1200 | CHANGE | to the 1600 floor; spread by original ATK and low DEF | Kaiser Dragon | 3, 16 |
| 10 | 0FB0 | Blackland Fire Dragon | DARK | Dragon | 1500 | **1670** | 800 | 800 | CHANGE | to the 1600 floor; spread by original ATK and low DEF | Skelgon | 4, 18 |
| 13 | 0FB3 | Tyhone | WIND | Winged Beast | 1200 | **1630** | 1400 | 1400 | CHANGE | to the 1600 floor; spread by original ATK and low DEF | Mavelus (recipe removed by our mod) | 2, 16 |
| 25 | 0FBF | Horn Imp | DARK | Fiend | 1300 | **1650** | 1000 | 1000 | CHANGE | to the 1600 floor; spread by original ATK and low DEF | - | 14 |
| 26 | 0FC0 | Battle Ox | EARTH | Beast-Warrior | 1700 | 1700 | 1000 | 1000 | KEEP | already 1600-1900 | Rabid Horseman | 14 |
| 27 | 0FC1 | Beaver Warrior | EARTH | Beast-Warrior | 1200 | **1630** | 1500 | 1500 | CHANGE | to the 1600 floor; spread by original ATK and low DEF | - | 2, 16 |
| 31 | 0FC5 | Koumori Dragon | DARK | Dragon | 1500 | **1660** | 1200 | 1200 | CHANGE | to the 1600 floor; spread by original ATK and low DEF | - | 14 |
| 32 | 0FC6 | Two-Headed King Rex | EARTH | Dinosaur | 1600 | **1700** | 1200 | 1200 | CHANGE | keeps its lead over the raised cards | Cyber Saurus, Bracchio-raidus | 18 |
| 36 | 0FCA | The Snake Hair | DARK | Zombie | 1500 | **1660** | 1200 | 1200 | CHANGE | to the 1600 floor; spread by original ATK and low DEF | Skelgon, Great Mammoth of Goldfine | 14 |
| 41 | 0FCF | Celtic Guardian | EARTH | Warrior | 1400 | **1650** | 1200 | 1200 | CHANGE | to the 1600 floor; spread by original ATK and low DEF | - | 1R, 16 |
| 46 | 0FD4 | Griffore | EARTH | Beast | 1200 | **1630** | 1500 | 1500 | CHANGE | to the 1600 floor; spread by original ATK and low DEF | - | 14 |
| 49 | 0FD7 | Big Insect | EARTH | Insect | 1200 | **1630** | 1500 | 1500 | CHANGE | to the 1600 floor; spread by original ATK and low DEF | - | 14 |
| 51 | 0FD9 | Armored Lizard | EARTH | Reptile | 1500 | **1660** | 1200 | 1200 | CHANGE | to the 1600 floor; spread by original ATK and low DEF | - | 3, 16 |
| 53 | 0FDB | Killer Needle | WIND | Insect | 1200 | **1640** | 1000 | 1000 | CHANGE | to the 1600 floor; spread by original ATK and low DEF | - | 3, 16 |
| 54 | 0FDC | Gokibore | EARTH | Insect | 1200 | **1630** | 1400 | 1400 | CHANGE | to the 1600 floor; spread by original ATK and low DEF | - | 14 |
| 60 | 0FE2 | Great White | WATER | Fish | 1600 | **1700** | 800 | 800 | CHANGE | keeps its lead over the raised cards | - | 14 |
| 62 | 0FE4 | Harpie Lady | WIND | Winged Beast | 1300 | **1640** | 1400 | 1400 | CHANGE | to the 1600 floor; spread by original ATK and low DEF | - | 3, 16 |
| 64 | 0FE6 | Tiger Axe | EARTH | Beast-Warrior | 1300 | **1640** | 1100 | 1100 | CHANGE | to the 1600 floor; spread by original ATK and low DEF | - | 18 |
| 66 | 0FE8 | Kojikocy | EARTH | Warrior | 1500 | **1660** | 1200 | 1200 | CHANGE | to the 1600 floor; spread by original ATK and low DEF | - | 3, 16 |
| 70 | 0FEC | Fiend Kraken | WATER | Aqua | 1200 | **1630** | 1400 | 1400 | CHANGE | to the 1600 floor; spread by original ATK and low DEF | - | 14 |
| 71 | 0FED | Jellyfish | WATER | Aqua | 1200 | **1630** | 1500 | 1500 | CHANGE | to the 1600 floor; spread by original ATK and low DEF | - | 4, 18 |
| 76 | 0FF2 | Krokodilus | WATER | Reptile | 1100 | **1620** | 1200 | 1200 | CHANGE | to the 1600 floor; spread by original ATK and low DEF | - | 14 |
| 78 | 0FF4 | Axe Raider | EARTH | Warrior | 1700 | 1700 | 1150 | 1150 | KEEP | already 1600-1900 | - | 18 |
| 80 | 0FF6 | Uraby | EARTH | Dinosaur | 1500 | **1670** | 800 | 800 | CHANGE | to the 1600 floor; spread by original ATK and low DEF | - | 2, 16 |
| 81 | 0FF7 | Crawling Dragon #2 | EARTH | Dinosaur | 1600 | **1700** | 1200 | 1200 | CHANGE | keeps its lead over the raised cards | Bracchio-raidus | 14 |
| 90 | 1001 | Mystic Horseman | EARTH | Beast | 1300 | **1640** | 1550 | 1550 | CHANGE | to the 1600 floor; spread by original ATK and low DEF | Rabid Horseman | 4, 18 |
| 110 | 1016 | That Which Feeds on Life | DARK | Fiend | 1200 | **1640** | 1000 | 1000 | CHANGE | to the 1600 floor; spread by original ATK and low DEF | - | 14 |
| 115 | 101B | Spirit of the Books | WIND | Winged Beast | 1400 | **1650** | 1200 | 1200 | CHANGE | to the 1600 floor; spread by original ATK and low DEF | - | 14 |
| 117 | 101D | Trial of Nightmare | DARK | Fiend | 1300 | **1650** | 900 | 900 | CHANGE | to the 1600 floor; spread by original ATK and low DEF | - | 1R, 16 |
| 119 | 101F | Sleeping Lion | EARTH | Beast | 700 | 700 | 1700 | 1700 | MANUAL | defensive specialist | - | 14 |
| 123 | 1023 | Faith Bird | WIND | Winged Beast | 1500 | **1660** | 1100 | 1100 | CHANGE | to the 1600 floor; spread by original ATK and low DEF | Crimson Sunbird | 14 |
| 144 | 1038 | Temple of Skulls | DARK | Zombie | 900 | 900 | 1300 | 1300 | MANUAL | defensive specialist | Skullbird | 13 |
| 147 | 103B | Lord of the Lamp | DARK | Fiend | 1400 | **1650** | 1200 | 1200 | CHANGE | to the 1600 floor; spread by original ATK and low DEF | Soul Hunter | 18 |
| 149 | 103D | Rhaimundos of the Red Sword | EARTH | Warrior | 1200 | **1630** | 1300 | 1300 | CHANGE | to the 1600 floor; spread by original ATK and low DEF | Vermillion Sparrow | 13 |
| 161 | 1049 | Lisark | EARTH | Beast | 1300 | **1640** | 1300 | 1300 | CHANGE | to the 1600 floor; spread by original ATK and low DEF | - | 13 |
| 162 | 104A | Lord of Zemia | DARK | Fiend | 1300 | **1650** | 1000 | 1000 | CHANGE | to the 1600 floor; spread by original ATK and low DEF | - | 13 |
| 167 | 1050 | Spirit of the Harp | LIGHT | Fairy | 800 | 800 | 2000 | 2000 | MANUAL | defensive specialist | - | 2, 16 |
| 182 | 1060 | Fiend Reflection #2 | LIGHT | Winged Beast | 1100 | **1620** | 1400 | 1400 | CHANGE | to the 1600 floor; spread by original ATK and low DEF | - | 1, 16 |
| 189 | 1067 | Turtle Tiger | WATER | Aqua | 1000 | **1610** | 1500 | 1500 | CHANGE | to the 1600 floor; spread by original ATK and low DEF | - | 1R |
| 190 | 1068 | Terra the Terrible | DARK | Fiend | 1200 | **1630** | 1300 | 1300 | CHANGE | to the 1600 floor; spread by original ATK and low DEF | - | 2, 16 |
| 192 | 106A | Arma Knight | WATER | Aqua | 1000 | **1620** | 1200 | 1200 | CHANGE | to the 1600 floor; spread by original ATK and low DEF | - | 13 |
| 197 | 106F | Frenzied Panda | EARTH | Beast | 1200 | **1640** | 1000 | 1000 | CHANGE | to the 1600 floor; spread by original ATK and low DEF | Barox | 2 |
| 209 | 107B | Aqua Madoor | WATER | Spellcaster | 1200 | 1200 | 2000 | 2000 | MANUAL | defensive specialist | - | 1R, 16R |
| 212 | 107E | Dryad | EARTH | Spellcaster | 1200 | **1630** | 1400 | 1400 | CHANGE | to the 1600 floor; spread by original ATK and low DEF | - | 13 |
| 220 | 1087 | Fiend Sword | DARK | Warrior | 1400 | **1660** | 800 | 800 | CHANGE | to the 1600 floor; spread by original ATK and low DEF | - | 13 |
| 228 | 108F | Dark Titan of Terror | DARK | Fiend | 1300 | **1640** | 1100 | 1100 | CHANGE | to the 1600 floor; spread by original ATK and low DEF | - | 13 |
| 229 | 1090 | Beautiful Headhuntress | EARTH | Warrior | 1600 | **1700** | 800 | 800 | CHANGE | keeps its lead over the raised cards | Warrior of Tradition | 13 |
| 231 | 1092 | Guardian of the Labyrinth | EARTH | Warrior | 1000 | **1620** | 1200 | 1200 | CHANGE | to the 1600 floor; spread by original ATK and low DEF | Giltia the D. Knight | 4 |
| 236 | 1097 | Dark Assailant | DARK | Zombie | 1200 | **1630** | 1200 | 1200 | CHANGE | to the 1600 floor; spread by original ATK and low DEF | - | 13 |
| 241 | 109C | One Who Hunts Souls | EARTH | Beast-Warrior | 1100 | **1630** | 1000 | 1000 | CHANGE | to the 1600 floor; spread by original ATK and low DEF | - | 13 |
| 243 | 109E | Master & Expert | EARTH | Beast | 1200 | **1640** | 1000 | 1000 | CHANGE | to the 1600 floor; spread by original ATK and low DEF | - | 13 |
| 244 | 109F | Water Omotics | WATER | Aqua | 1400 | **1650** | 1200 | 1200 | CHANGE | to the 1600 floor; spread by original ATK and low DEF | - | 3, 16 |
| 250 | 10A5 | Prevent Rat | EARTH | Beast | 500 | 500 | 2000 | 2000 | MANUAL | defensive specialist | - | 4 |
| 253 | 10A9 | Ancient Sorcerer | DARK | Spellcaster | 1000 | **1610** | 1300 | 1300 | CHANGE | to the 1600 floor; spread by original ATK and low DEF | - | 13 |
| 269 | 10B9 | Ground Attacker Bugroth | EARTH | Machine | 1500 | **1670** | 1000 | 1000 | CHANGE | to the 1600 floor; spread by original ATK and low DEF | Amphibious Bugroth | 3, 16 |
| 274 | 10BE | Protector of the Throne | EARTH | Warrior | 800 | 800 | 1500 | 1500 | MANUAL | defensive specialist | Giltia the D. Knight | 4 |
| 275 | 10BF | Mystic Clown | DARK | Fiend | 1500 | **1670** | 1000 | 1000 | CHANGE | to the 1600 floor; spread by original ATK and low DEF | - | 13 |
| 281 | 10C5 | Ogre of the Black Shadow | EARTH | Beast-Warrior | 1200 | **1630** | 1400 | 1400 | CHANGE | to the 1600 floor; spread by original ATK and low DEF | - | 13 |
| 283 | 10C8 | Moon Envoy | LIGHT | Warrior | 1100 | **1630** | 1000 | 1000 | CHANGE | to the 1600 floor; spread by original ATK and low DEF | - | 13 |
| 284 | 10C9 | Fireyarou | FIRE | Pyro | 1300 | **1650** | 1000 | 1000 | CHANGE | to the 1600 floor; spread by original ATK and low DEF | Vermillion Sparrow | 2, 16 |
| 286 | 10CB | Masaki the Legendary Swordsman | EARTH | Warrior | 1100 | **1630** | 1100 | 1100 | CHANGE | to the 1600 floor; spread by original ATK and low DEF | Flame Swordsman | 1, 16 |
| 290 | 10CF | Cyber Soldier of Darkworld | DARK | Machine | 1400 | **1650** | 1200 | 1200 | CHANGE | to the 1600 floor; spread by original ATK and low DEF | - | 13 |
| 340 | 1105 | Yaranzo | DARK | Zombie | 1300 | **1640** | 1500 | 1500 | CHANGE | to the 1600 floor; spread by original ATK and low DEF | - | 13 |
| 341 | 1106 | Kanan the Swordmistress | EARTH | Warrior | 1400 | **1650** | 1400 | 1400 | CHANGE | to the 1600 floor; spread by original ATK and low DEF | - | 13 |
| 342 | 1107 | Takriminos | WATER | Sea Serpent | 1500 | **1660** | 1200 | 1200 | CHANGE | to the 1600 floor; spread by original ATK and low DEF | - | 13 |
| 350 | 110F | Flying Penguin | WATER | Aqua | 1200 | **1640** | 1000 | 1000 | CHANGE | to the 1600 floor; spread by original ATK and low DEF | - | 13 |
| 352 | 1111 | Fairy's Gift | LIGHT | Spellcaster | 1400 | **1660** | 1000 | 1000 | CHANGE | to the 1600 floor; spread by original ATK and low DEF | - | 13 |
| 366 | 111F | Ryu-Kishin Powered | DARK | Fiend | 1600 | **1700** | 1200 | 1200 | CHANGE | keeps its lead over the raised cards | - | 4, 18 |
| 368 | 1121 | La Jinn the Mystical Genie of the Lamp | DARK | Fiend | 1800 | 1800 | 1000 | 1000 | KEEP | already 1600-1900 | - | 3R |
| 370 | 1123 | Toon Alligator | WATER | Reptile | 800 | 800 | 1600 | 1600 | MANUAL | defensive specialist | - | 12 |
| 373 | 1126 | Dark Rabbit | DARK | Beast | 1100 | **1620** | 1500 | 1500 | CHANGE | to the 1600 floor; spread by original ATK and low DEF | - | 12 |
| 394 | 113C | Yaiba Robo | DARK | Machine | 1000 | **1610** | 1300 | 1300 | CHANGE | to the 1600 floor; spread by original ATK and low DEF | - | 12 |
| 399 | 1142 | Giga-Tech Wolf | FIRE | Machine | 1200 | **1630** | 1400 | 1400 | CHANGE | to the 1600 floor; spread by original ATK and low DEF | Labyrinth Tank | 4, 18 |
| 402 | 1145 | Mechanicalchaser | DARK | Machine | 1850 | **1900** | 800 | 800 | CHANGE | one of the best Level 4 cards; already in a late pack | - | 18 |
| 403 | 1146 | Blocker | DARK | Machine | 850 | 850 | 1800 | 1800 | MANUAL | defensive specialist | - | 12 |
| 405 | 1148 | Golgoil | EARTH | Machine | 900 | 900 | 1600 | 1600 | MANUAL | defensive specialist | - | 12 |
| 416 | 1154 | Water Magician | WATER | Aqua | 1400 | **1660** | 1000 | 1000 | CHANGE | to the 1600 floor; spread by original ATK and low DEF | Marine Beast | 12 |
| 419 | 1157 | Ancient Elf | LIGHT | Spellcaster | 1450 | **1660** | 1200 | 1200 | CHANGE | to the 1600 floor; spread by original ATK and low DEF | Mystical Sand | 3 |
| 421 | 1159 | Water Girl | WATER | Aqua | 1250 | **1640** | 1000 | 1000 | CHANGE | to the 1600 floor; spread by original ATK and low DEF | - | 12 |
| 426 | 115E | 7 Colored Fish | WATER | Fish | 1800 | 1800 | 800 | 800 | KEEP | already 1600-1900 | - | 4, 18 |
| 431 | 1163 | Guardian of the Sea | WATER | Aqua | 1300 | **1650** | 1000 | 1000 | CHANGE | to the 1600 floor; spread by original ATK and low DEF | Amphibious Bugroth | 12 |
| 433 | 1165 | Giant Red Seasnake | WATER | Aqua | 1800 | 1800 | 800 | 800 | KEEP | already 1600-1900 | - | 18 |
| 440 | 116C | Destroyer Golem | EARTH | Rock | 1500 | **1670** | 1000 | 1000 | CHANGE | to the 1600 floor; spread by original ATK and low DEF | - | 3, 16 |
| 441 | 116D | Barrel Rock | EARTH | Rock | 1000 | **1610** | 1300 | 1300 | CHANGE | to the 1600 floor; spread by original ATK and low DEF | - | 12 |
| 442 | 116E | Minomushi Warrior | EARTH | Rock | 1300 | **1640** | 1200 | 1200 | CHANGE | to the 1600 floor; spread by original ATK and low DEF | - | 12 |
| 443 | 116F | Stone Ghost | EARTH | Rock | 1200 | **1640** | 1000 | 1000 | CHANGE | to the 1600 floor; spread by original ATK and low DEF | - | 12 |
| 445 | 1171 | Tripwire Beast | EARTH | Thunder | 1200 | **1630** | 1300 | 1300 | CHANGE | to the 1600 floor; spread by original ATK and low DEF | - | 2 |
| 452 | 1178 | Skull Red Bird | WIND | Winged Beast | 1550 | **1670** | 1200 | 1200 | CHANGE | to the 1600 floor; spread by original ATK and low DEF | Crimson Sunbird | 2, 16 |
| 456 | 117C | Magical Ghost | DARK | Zombie | 1300 | **1640** | 1400 | 1400 | CHANGE | to the 1600 floor; spread by original ATK and low DEF | - | 12 |
| 460 | 1180 | Sea Kamen | WATER | Aqua | 1100 | **1620** | 1300 | 1300 | CHANGE | to the 1600 floor; spread by original ATK and low DEF | Man-eating Black Shark | 12 |
| 466 | 1186 | Kuwagata Alpha | EARTH | Insect | 1250 | **1640** | 1000 | 1000 | CHANGE | to the 1600 floor; spread by original ATK and low DEF | Kwagar Hercules | 12 |
| 482 | 1196 | Wilmee | EARTH | Beast | 1000 | **1620** | 1200 | 1200 | CHANGE | to the 1600 floor; spread by original ATK and low DEF | - | 12 |
| 487 | 119C | D. Human | EARTH | Warrior | 1300 | **1640** | 1100 | 1100 | CHANGE | to the 1600 floor; spread by original ATK and low DEF | - | 12 |
| 491 | 11A1 | Crazy Fish | WATER | Fish | 1600 | **1700** | 1200 | 1200 | CHANGE | keeps its lead over the raised cards | - | 12 |
| 495 | 11A5 | Bean Soldier | EARTH | Plant | 1400 | **1650** | 1300 | 1300 | CHANGE | to the 1600 floor; spread by original ATK and low DEF | - | 12 |
| 497 | 11A7 | Guardian of the Throne Room | LIGHT | Machine | 1650 | 1650 | 1600 | 1600 | KEEP | already 1600-1900 | - | 6, 15 |
| 498 | 11A8 | Brave Scizzar | DARK | Machine | 1300 | **1650** | 1000 | 1000 | CHANGE | to the 1600 floor; spread by original ATK and low DEF | - | 12 |
| 499 | 11A9 | The Statue of Easter Island | EARTH | Rock | 1100 | **1620** | 1400 | 1400 | CHANGE | to the 1600 floor; spread by original ATK and low DEF | - | 18 |
| 503 | 11AD | Fire Kraken | FIRE | Aqua | 1600 | 1600 | 1500 | 1500 | KEEP | already 1600-1900 | - | 6 |
| 516 | 11BA | Gemini Elf | EARTH | Spellcaster | 1900 | 1900 | 900 | 900 | KEEP | already 1600-1900 | - | 18R |
| 519 | 11BD | Kamakiriman | EARTH | Insect | 1150 | **1630** | 1400 | 1400 | CHANGE | to the 1600 floor; spread by original ATK and low DEF | - | 12 |
| 527 | 11C5 | Tongyo | WATER | Fish | 1350 | **1660** | 800 | 800 | CHANGE | to the 1600 floor; spread by original ATK and low DEF | Deepsea Shark | 3 |
| 530 | 11C8 | Wow Warrior | WATER | Fish | 1250 | **1640** | 900 | 900 | CHANGE | to the 1600 floor; spread by original ATK and low DEF | - | 12 |
| 534 | 11CC | Behegon | WATER | Aqua | 1350 | **1650** | 1000 | 1000 | CHANGE | to the 1600 floor; spread by original ATK and low DEF | Marine Beast | 12 |
| 536 | 11CE | Winged Dragon, Guardian of the Fortress #2 | WIND | Winged Beast | 1200 | **1640** | 1000 | 1000 | CHANGE | to the 1600 floor; spread by original ATK and low DEF | - | 12 |
| 544 | 11D6 | Invader from Another Dimension | DARK | Fiend | 950 | **1610** | 1400 | 1400 | CHANGE | to the 1600 floor; spread by original ATK and low DEF | Soul Hunter | 12 |
| 545 | 11D7 | Lesser Dragon | WIND | Dragon | 1200 | **1640** | 1000 | 1000 | CHANGE | to the 1600 floor; spread by original ATK and low DEF | Metal Dragon | 2, 16 |
| 565 | 11EB | Takuhee | WIND | Winged Beast | 1450 | **1660** | 1000 | 1000 | CHANGE | to the 1600 floor; spread by original ATK and low DEF | Skullbird | 18 |
| 571 | 11F1 | Mon Larvas | EARTH | Beast | 1300 | **1640** | 1400 | 1400 | CHANGE | to the 1600 floor; spread by original ATK and low DEF | - | 11 |
| 579 | 11F9 | Fiend Reflection #1 | WIND | Winged Beast | 1300 | **1640** | 1400 | 1400 | CHANGE | to the 1600 floor; spread by original ATK and low DEF | - | 11 |
| 580 | 11FA | Ghoul with an Appetite | DARK | Zombie | 1600 | **1700** | 1200 | 1200 | CHANGE | keeps its lead over the raised cards | - | 11 |
| 581 | 11FB | Pale Beast | EARTH | Beast | 1500 | **1660** | 1200 | 1200 | CHANGE | to the 1600 floor; spread by original ATK and low DEF | - | 3, 16 |
| 583 | 11FD | Violent Rain | WATER | Aqua | 1550 | **1670** | 800 | 800 | CHANGE | to the 1600 floor; spread by original ATK and low DEF | - | 11 |
| 584 | 11FE | Key Mace #2 | DARK | Fiend | 1050 | **1620** | 1200 | 1200 | CHANGE | to the 1600 floor; spread by original ATK and low DEF | - | 11 |
| 587 | 1201 | Fairy Dragon | WIND | Dragon | 1100 | **1620** | 1200 | 1200 | CHANGE | to the 1600 floor; spread by original ATK and low DEF | Kaiser Dragon, Aqua Dragon | 11 |
| 591 | 1205 | Great Bill | EARTH | Beast | 1250 | **1640** | 1300 | 1300 | CHANGE | to the 1600 floor; spread by original ATK and low DEF | - | 11 |
| 592 | 1206 | Shining Friendship | LIGHT | Fairy | 1300 | **1640** | 1100 | 1100 | CHANGE | to the 1600 floor; spread by original ATK and low DEF | - | 18 |
| 599 | 120D | Armored Starfish | WATER | Aqua | 850 | 850 | 1400 | 1400 | MANUAL | defensive specialist | - | 2 |
| 604 | 1212 | Snakeyashi | EARTH | Plant | 1000 | **1620** | 1200 | 1200 | CHANGE | to the 1600 floor; spread by original ATK and low DEF | Rose Spectre of Dunn | 11 |
| 607 | 1215 | The Thing That Hides in the Mud | EARTH | Rock | 1200 | **1630** | 1300 | 1300 | CHANGE | to the 1600 floor; spread by original ATK and low DEF | - | 11 |
| 608 | 1216 | High Tide Gyojin | WATER | Aqua | 1650 | **1700** | 1300 | 1300 | CHANGE | keeps its lead over the raised cards | - | 6, 15 |
| 609 | 1217 | Fairy of the Fountain | WATER | Aqua | 1600 | **1700** | 1100 | 1100 | CHANGE | keeps its lead over the raised cards | - | 18 |
| 610 | 1218 | Amazon of the Seas | WATER | Fish | 1300 | **1640** | 1400 | 1400 | CHANGE | to the 1600 floor; spread by original ATK and low DEF | Aqua Dragon, Man-eating Black Shark | 11 |
| 614 | 121C | Ancient Lizard Warrior | EARTH | Reptile | 1400 | **1650** | 1100 | 1100 | CHANGE | to the 1600 floor; spread by original ATK and low DEF | - | 3, 16 |
| 615 | 121D | Maiden of the Moonlight | LIGHT | Spellcaster | 1500 | **1660** | 1300 | 1300 | CHANGE | to the 1600 floor; spread by original ATK and low DEF | - | 18 |
| 618 | 1220 | Night Lizard | WATER | Aqua | 1150 | **1630** | 1300 | 1300 | CHANGE | to the 1600 floor; spread by original ATK and low DEF | - | 11 |
| 620 | 1222 | Blue-Winged Crown | WIND | Winged Beast | 1600 | **1700** | 1200 | 1200 | CHANGE | keeps its lead over the raised cards | Punished Eagle | 4 |
| 627 | 1229 | Disk Magician | DARK | Machine | 1350 | **1650** | 1000 | 1000 | CHANGE | to the 1600 floor; spread by original ATK and low DEF | - | 3 |
| 631 | 122D | Hyosube | WATER | Aqua | 1500 | **1670** | 900 | 900 | CHANGE | to the 1600 floor; spread by original ATK and low DEF | Roaring Ocean Snake | 3, 16 |
| 633 | 122F | Hibikime | EARTH | Warrior | 1450 | **1660** | 1000 | 1000 | CHANGE | to the 1600 floor; spread by original ATK and low DEF | Empress Judge | 3 |
| 634 | 1230 | Whiptail Crow | DARK | Fiend | 1650 | 1650 | 1600 | 1600 | KEEP | already 1600-1900 | - | 6 |
| 685 | 127B | Red Archery Girl | WATER | Aqua | 1400 | **1650** | 1500 | 1500 | CHANGE | to the 1600 floor; spread by original ATK and low DEF | - | 6, 15 |
| 696 | 1288 | Alpha The Magnet Warrior | EARTH | Rock | 1400 | 1400 | 1700 | 1700 | MANUAL | defensive specialist | - | 6R |
| 700 | 1290 | Three-Headed Geedo | DARK | Fiend | 1200 | **1630** | 1400 | 1400 | CHANGE | to the 1600 floor; spread by original ATK and low DEF | - | 8, 15 |
| 701 | 1291 | Gazelle the King of Mythical Beasts | EARTH | Beast | 1500 | **1660** | 1200 | 1200 | CHANGE | to the 1600 floor; spread by original ATK and low DEF | - | 4R, 18 |
| 705 | 129B | Beta The Magnet Warrior | EARTH | Rock | 1700 | 1700 | 1600 | 1600 | KEEP | already 1600-1900 | - | 6R |
| 708 | 129F | Alligator's Sword | EARTH | Beast | 1500 | **1660** | 1200 | 1200 | CHANGE | to the 1600 floor; spread by original ATK and low DEF | Alligator's Sword Dragon | 7 |
| 717 | 12B2 | Dunames Dark Witch | LIGHT | Fairy | 1800 | 1800 | 1050 | 1050 | KEEP | already 1600-1900 | - | 7R |
| 721 | 12B8 | Gamma The Magnet Warrior | EARTH | Rock | 1500 | 1500 | 1800 | 1800 | MANUAL | defensive specialist | - | 6R |
| 777 | 1311 | Neo the Magic Swordsman | LIGHT | Spellcaster | 1700 | 1700 | 1000 | 1000 | KEEP | already 1600-1900 | - | 10 |
| 778 | 1312 | Baron of the Fiend Sword | DARK | Fiend | 1550 | **1670** | 800 | 800 | CHANGE | to the 1600 floor; spread by original ATK and low DEF | - | 10 |
| 779 | 1313 | Man-Eating Treasure Chest | DARK | Fiend | 1600 | **1700** | 1000 | 1000 | CHANGE | keeps its lead over the raised cards | - | 11 |
| 863 | 136D | Darkfire Soldier #1 | FIRE | Pyro | 1700 | 1700 | 1150 | 1150 | KEEP | already 1600-1900 | - | 8 |
| 865 | 136F | Darkfire Soldier #2 | FIRE | Pyro | 1700 | 1700 | 1100 | 1100 | KEEP | already 1600-1900 | - | 8, 15 |
| 867 | 1371 | Cyber Falcon | WIND | Machine | 1400 | **1650** | 1200 | 1200 | CHANGE | to the 1600 floor; spread by original ATK and low DEF | - | 8, 15 |
| 869 | 1373 | Flying Kamakiri #2 | WIND | Insect | 1500 | **1670** | 800 | 800 | CHANGE | to the 1600 floor; spread by original ATK and low DEF | - | 8, 15 |
| 870 | 1374 | Harpie's Brother | WIND | Winged Beast | 1800 | 1800 | 600 | 600 | KEEP | already 1600-1900 | - | 8, 15 |
| 871 | 1375 | Oni Tank T-34 | EARTH | Machine | 1400 | 1400 | 1700 | 1700 | MANUAL | defensive specialist | - | 9 |
| 872 | 1376 | Overdrive | EARTH | Machine | 1600 | 1600 | 1500 | 1500 | KEEP | already 1600-1900 | - | 9 |
| 886 | 138C | Vorse Raider | DARK | Beast-Warrior | 1900 | 1900 | 1200 | 1200 | KEEP | already 1600-1900 | - | 12R |
| 893 | 139A | Wolf Axwielder | EARTH | Beast-Warrior | 1650 | **1700** | 1000 | 1000 | CHANGE | keeps its lead over the raised cards | - | 13 |
| 900 | 13A3 | Robotic Knight | FIRE | Machine | 1600 | 1600 | 1800 | 1800 | MANUAL | defensive specialist | - | 13 |
| 905 | 13AC | Souleater | EARTH | Fish | 1200 | **1660** | 0 | 0 | CHANGE | to the 1600 floor; spread by original ATK and low DEF | - | 14 |
| 911 | 13C4 | Humanoid Slime | WATER | Aqua | 800 | 800 | 2000 | 2000 | MANUAL | defensive specialist | Humanoid Worm Drake | 10, 17 |
| 912 | 13C5 | Worm Drake | EARTH | Reptile | 1400 | **1650** | 1500 | 1500 | CHANGE | to the 1600 floor; spread by original ATK and low DEF | Humanoid Worm Drake | 10, 17 |
| 915 | 13C9 | Flying Fish | WIND | Fish | 800 | 800 | 500 | 500 | MANUAL | very low on purpose (support card target) | - | 10 |
| 922 | 13E2 | Shining Abyss | LIGHT | Fairy | 1600 | 1600 | 1800 | 1800 | MANUAL | defensive specialist | - | 10, 17 |
| 925 | 13E5 | Grand Tiki Elder | DARK | Fiend | 1500 | **1670** | 800 | 800 | CHANGE | to the 1600 floor; spread by original ATK and low DEF | - | 10R, 17 |
| 927 | 13E7 | Melchid the Four-Face Beast | DARK | Fiend | 1500 | **1660** | 1200 | 1200 | CHANGE | to the 1600 floor; spread by original ATK and low DEF | - | 10, 17 |
| 955 | 1410 | Girochin Kuwagata | WIND | Insect | 1700 | 1700 | 1000 | 1000 | KEEP | already 1600-1900 | - | 9 |
| 959 | 1414 | Gradius | LIGHT | Machine | 1200 | **1640** | 800 | 800 | CHANGE | to the 1600 floor; spread by original ATK and low DEF | - | 9, 17R |
| 962 | 1417 | Skull Mariner | WATER | Warrior | 1600 | **1700** | 900 | 900 | CHANGE | keeps its lead over the raised cards | - | 9 |
| 965 | 141A | Island Turtle | WATER | Aqua | 1100 | 1100 | 2000 | 2000 | MANUAL | defensive specialist | - | 9 |
| 999 | 1463 | The Portrait's Secret | EARTH | Fiend | 1200 | **1630** | 1500 | 1500 | CHANGE | to the 1600 floor; spread by original ATK and low DEF | - | 11, 17 |
| 1000 | 1464 | The Gross Ghost of Fled Dreams | DARK | Fiend | 1300 | 1300 | 1800 | 1800 | MANUAL | defensive specialist | - | 11, 17 |
| 1001 | 1465 | Headless Knight | EARTH | Fiend | 1450 | 1450 | 1700 | 1700 | MANUAL | defensive specialist | - | 11, 17 |
| 1005 | 146A | Earthbound Spirit | EARTH | Fiend | 500 | 500 | 2000 | 2000 | MANUAL | defensive specialist | - | 11R, 17 |
| 1046 | 14BD | Opticlops | DARK | Fiend | 1800 | 1800 | 1700 | 1700 | KEEP | already 1600-1900 | - | 12R, 19 |
| 1051 | 14C8 | Warrior Dai Grepher | EARTH | Warrior | 1700 | 1700 | 1600 | 1600 | KEEP | already 1600-1900 | - | 12, 19 |
| 1059 | 14D8 | The Dragon dwelling in the Cave | WIND | Dragon | 1300 | 1300 | 2000 | 2000 | MANUAL | defensive specialist | - | 12 |
| 1115 | 1582 | Master Kyonshee | EARTH | Zombie | 1750 | 1750 | 1000 | 1000 | KEEP | already 1600-1900 | - | 16 |
| 1116 | 1583 | Kabazauls | WATER | Dinosaur | 1700 | 1700 | 1500 | 1500 | KEEP | already 1600-1900 | - | 16 |
| 1117 | 1584 | Inpachi | EARTH | Machine | 1600 | 1600 | 1900 | 1900 | MANUAL | defensive specialist | - | 16 |

### Level 4 Effect Monsters (72)

| No. | ID | Name | Attr. | Type | ATK now | ATK new | DEF now | DEF new | Class | Reason | Fusion | Packs |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 94 | 1005 | Crass Clown | DARK | Fiend | 1350 | **1600** | 1400 | 1400 | CHANGE | weak or conditional effect: brought up to the floor | Bickuribox | 4, 18 |
| 107 | 1013 | Goddess with the Third Eye | LIGHT | Fairy | 1200 | 1200 | 1000 | 1000 | MANUAL | below 1600 on purpose: the effect is the point | - | 18 |
| 216 | 1082 | Masked Sorcerer | DARK | Spellcaster | 900 | 900 | 1400 | 1400 | MANUAL | below 1600 on purpose: the effect is the point | - | 3R, 16R |
| 252 | 10A8 | Beastking of the Swamps | WATER | Aqua | 1000 | 1000 | 1100 | 1100 | MANUAL | below 1600 on purpose: the effect is the point | - | 18 |
| 356 | 1115 | Jirai Gumo | EARTH | Insect | 2200 | 2200 | 100 | 100 | MANUAL | above 1900, paid for by a drawback | - | 4, 18 |
| 448 | 1174 | The Immortal of Thunder | LIGHT | Thunder | 1500 | **1700** | 1300 | 1300 | CHANGE | weak or conditional effect: brought up to the floor | - | 4, 18 |
| 479 | 1193 | Maha Vailo | LIGHT | Spellcaster | 1550 | **1600** | 1400 | 1400 | CHANGE | weak or conditional effect: brought up to the floor | - | 6, 15R |
| 496 | 11A6 | Cannon Soldier | DARK | Machine | 1400 | 1400 | 1300 | 1300 | MANUAL | below 1600 on purpose: the effect is the point | Labyrinth Tank | 4R, 18R |
| 507 | 11B1 | The Bistro Butcher | DARK | Fiend | 1800 | 1800 | 1000 | 1000 | KEEP | already 1600-1900 | - | 4, 18 |
| 535 | 11CD | Dark Elf | DARK | Spellcaster | 2000 | 2000 | 800 | 800 | MANUAL | above 1900, paid for by a drawback | - | 4, 18 |
| 558 | 11E4 | Witch of the Black Forest | DARK | Spellcaster | 1100 | 1100 | 1200 | 1200 | MANUAL | below 1600 on purpose: the effect is the point | Musician King (recipe removed by our mod) | 4R, 18R |
| 567 | 11ED | Weather Report | WATER | Aqua | 950 | **1600** | 1500 | 1500 | CHANGE | weak or conditional effect: brought up to the floor | - | 6, 15 |
| 600 | 120E | Hourglass of Courage | LIGHT | Fairy | 1100 | 1100 | 1200 | 1200 | MANUAL | below 1600 on purpose: the effect is the point | - | 18 |
| 625 | 1227 | Invader of the Throne | EARTH | Warrior | 1350 | 1350 | 1700 | 1700 | MANUAL | below 1600 on purpose: the effect is the point | - | 6R, 15 |
| 688 | 127E | Toon Mermaid | WATER | Aqua | 1400 | 1400 | 1500 | 1500 | MANUAL | below 1600 on purpose: the effect is the point | - | 7R, 15 |
| 699 | 128F | Panther Warrior | EARTH | Beast-Warrior | 2000 | 2000 | 1600 | 1600 | MANUAL | above 1900, paid for by a drawback | - | 8 |
| 706 | 129C | Big Shield Gardna | EARTH | Warrior | 100 | 100 | 2600 | 2600 | MANUAL | below 1600 on purpose: the effect is the point | - | 15R |
| 809 | 1333 | Giant Rat | EARTH | Beast | 1400 | 1400 | 1450 | 1450 | KEEP | searcher/recruiter: raising it above 1500 would stop these cards from finding each other | - | 7, 15R |
| 810 | 1334 | Senju of the Thousand Hands | LIGHT | Fairy | 1400 | 1400 | 1000 | 1000 | KEEP | searcher/recruiter: raising it above 1500 would stop these cards from finding each other | - | 7R, 15 |
| 811 | 1335 | UFO Turtle | FIRE | Machine | 1400 | 1400 | 1200 | 1200 | KEEP | searcher/recruiter: raising it above 1500 would stop these cards from finding each other | - | 7, 15 |
| 812 | 1336 | Flash Assailant | DARK | Fiend | 2000 | 2000 | 2000 | 2000 | MANUAL | above 1900, paid for by a drawback | - | 7, 15 |
| 814 | 1338 | Dark Zebra | EARTH | Beast | 1800 | 1800 | 400 | 400 | KEEP | already 1600-1900 | - | 7, 15 |
| 818 | 133C | Shining Angel | LIGHT | Fairy | 1400 | 1400 | 800 | 800 | KEEP | searcher/recruiter: raising it above 1500 would stop these cards from finding each other | - | 7, 15 |
| 819 | 133D | Boar Soldier | EARTH | Beast-Warrior | 2000 | 2000 | 500 | 500 | MANUAL | above 1900, paid for by a drawback | - | 7, 15 |
| 820 | 133E | Mother Grizzly | WATER | Beast-Warrior | 1400 | 1400 | 1000 | 1000 | KEEP | searcher/recruiter: raising it above 1500 would stop these cards from finding each other | - | 7, 15 |
| 821 | 133F | Flying Kamakiri #1 | WIND | Insect | 1400 | 1400 | 900 | 900 | KEEP | searcher/recruiter: raising it above 1500 would stop these cards from finding each other | - | 7, 15 |
| 823 | 1341 | Sonic Bird | WIND | Winged Beast | 1400 | 1400 | 1000 | 1000 | KEEP | searcher/recruiter: raising it above 1500 would stop these cards from finding each other | - | 7, 15 |
| 824 | 1342 | Mystic Tomato | DARK | Plant | 1400 | 1400 | 1100 | 1100 | KEEP | searcher/recruiter: raising it above 1500 would stop these cards from finding each other | - | 7, 15R |
| 892 | 1398 | King Tiger Wanghu | EARTH | Beast | 1700 | 1700 | 1000 | 1000 | KEEP | already 1600-1900 | - | 14R, 19R |
| 895 | 139D | Birdface | WIND | Winged Beast | 1600 | 1600 | 1600 | 1600 | KEEP | already 1600-1900 | - | 14, 19 |
| 896 | 139E | Kryuel | DARK | Fiend | 1000 | 1000 | 1700 | 1700 | MANUAL | below 1600 on purpose: the effect is the point | - | 14, 19 |
| 899 | 13A2 | Maiden of The Aqua | WATER | Aqua | 700 | 700 | 2000 | 2000 | MANUAL | below 1600 on purpose: the effect is the point | - | 14R, 19 |
| 901 | 13A4 | Thunder Nyan Nyan | LIGHT | Thunder | 1900 | 1900 | 800 | 800 | KEEP | already 1600-1900 | - | 13R, 19R |
| 906 | 13AD | Slate Warrior | WIND | Fiend | 1900 | 1900 | 400 | 400 | KEEP | already 1600-1900 | - | 13R |
| 914 | 13C7 | Revival Jam | WATER | Aqua | 1500 | 1500 | 500 | 500 | MANUAL | below 1600 on purpose: the effect is the point | - | 10R, 17 |
| 928 | 13E8 | Nuvia the Wicked | DARK | Fiend | 2000 | 2000 | 800 | 800 | MANUAL | above 1900, paid for by a drawback | - | 10R, 17R |
| 961 | 1416 | Mad Sword Beast | EARTH | Dinosaur | 1400 | **1700** | 1200 | 1200 | CHANGE | weak or conditional effect: brought up to the floor | - | 9, 17R |
| 964 | 1419 | Goblin Attack Force | EARTH | Warrior | 2300 | 2300 | 0 | 0 | MANUAL | above 1900, paid for by a drawback | - | 9, 17R |
| 976 | 1449 | Lady Panther | EARTH | Beast-Warrior | 1400 | **1600** | 1300 | 1300 | CHANGE | weak or conditional effect: brought up to the floor | - | 10, 17 |
| 977 | 144A | The Unfriendly Amazon | EARTH | Warrior | 2000 | 2000 | 1000 | 1000 | MANUAL | above 1900, paid for by a drawback | - | 10, 17 |
| 978 | 144B | Amazon Archer | EARTH | Warrior | 1400 | **1600** | 1000 | 1000 | CHANGE | weak or conditional effect: brought up to the floor | - | 10, 17 |
| 979 | 144C | Crimson Sentry | FIRE | Warrior | 1500 | **1600** | 1200 | 1200 | CHANGE | weak or conditional effect: brought up to the floor | - | 10, 17 |
| 980 | 144D | Fire Princess | FIRE | Pyro | 1300 | 1300 | 1500 | 1500 | MANUAL | below 1600 on purpose: the effect is the point | - | 10R, 17R |
| 981 | 144E | Lady Assailant of Flames | FIRE | Pyro | 1500 | **1600** | 1000 | 1000 | CHANGE | weak or conditional effect: brought up to the floor | - | 10, 17 |
| 982 | 144F | Fire Sorcerer | FIRE | Spellcaster | 1000 | 1000 | 1500 | 1500 | MANUAL | below 1600 on purpose: the effect is the point | - | 10, 17 |
| 984 | 1451 | Dancing Fairy | WIND | Fairy | 1700 | 1700 | 1000 | 1000 | KEEP | already 1600-1900 | - | 10, 17 |
| 987 | 1454 | Cure Mermaid | WATER | Fish | 1500 | 1500 | 800 | 800 | MANUAL | below 1600 on purpose: the effect is the point | - | 10, 17 |
| 988 | 1455 | Hysteric Fairy | LIGHT | Fairy | 1800 | 1800 | 500 | 500 | KEEP | already 1600-1900 | - | 10, 17 |
| 990 | 1457 | The Forgiving Maiden | LIGHT | Fairy | 850 | 850 | 2000 | 2000 | MANUAL | below 1600 on purpose: the effect is the point | St. Joan | 10, 17 |
| 1009 | 147D | Zombyra the Dark | DARK | Warrior | 2100 | 2100 | 500 | 500 | MANUAL | above 1900, paid for by a drawback | The Last Warrior from Another Planet | 11R, 17R |
| 1012 | 1480 | Kycoo the Ghost Destroyer | DARK | Spellcaster | 1800 | 1800 | 700 | 700 | KEEP | already 1600-1900 | - | 11, 17R |
| 1014 | 1482 | Bazoo the Soul-Eater | EARTH | Beast | 1600 | 1600 | 900 | 900 | KEEP | already 1600-1900 | - | 11, 17R |
| 1016 | 1484 | Spirit of Flames | FIRE | Pyro | 1700 | 1700 | 1000 | 1000 | KEEP | already 1600-1900 | - | 11, 17 |
| 1017 | 1485 | Aqua Spirit | WATER | Aqua | 1600 | 1600 | 1200 | 1200 | KEEP | already 1600-1900 | - | 11, 17 |
| 1018 | 1486 | The Rock Spirit | EARTH | Rock | 1700 | 1700 | 1000 | 1000 | KEEP | already 1600-1900 | - | 11, 17 |
| 1019 | 1487 | Garuda the Wind Spirit | WIND | Winged Beast | 1600 | 1600 | 1200 | 1200 | KEEP | already 1600-1900 | - | 11, 17 |
| 1021 | 1489 | Tornado Bird | WIND | Winged Beast | 1100 | 1100 | 1000 | 1000 | MANUAL | below 1600 on purpose: the effect is the point | - | 11, 17 |
| 1022 | 148B | Supply | EARTH | Warrior | 1300 | **1600** | 800 | 800 | CHANGE | weak or conditional effect: brought up to the floor | - | 11, 17 |
| 1050 | 14C5 | Throwstone Unit | EARTH | Warrior | 900 | 900 | 2000 | 2000 | MANUAL | below 1600 on purpose: the effect is the point | - | 12, 19 |
| 1052 | 14CB | Exiled Force | EARTH | Warrior | 1000 | 1000 | 1000 | 1000 | MANUAL | below 1600 on purpose: the effect is the point | - | 12, 19R |
| 1058 | 14D6 | Spear Dragon | WIND | Dragon | 1900 | 1900 | 0 | 0 | KEEP | already 1600-1900 | - | 12R, 19R |
| 1061 | 14DB | Cave Dragon | WIND | Dragon | 2000 | 2000 | 100 | 100 | MANUAL | above 1900, paid for by a drawback | - | 12, 19 |
| 1073 | 1500 | Susa Soldier | EARTH | Thunder | 2000 | 2000 | 1600 | 1600 | MANUAL | above 1900, paid for by a drawback | - | 13R, 19R |
| 1077 | 1506 | Fushi No Tori | FIRE | Winged Beast | 1200 | 1200 | 0 | 0 | MANUAL | below 1600 on purpose: the effect is the point | - | 13, 19 |
| 1088 | 1525 | Poison Mummy | EARTH | Zombie | 1000 | 1000 | 1800 | 1800 | MANUAL | below 1600 on purpose: the effect is the point | - | 14 |
| 1090 | 1527 | Royal Keeper | EARTH | Zombie | 1600 | 1600 | 1700 | 1700 | KEEP | already 1600-1900 | - | 14, 19 |
| 1096 | 152F | Pyramid Turtle | EARTH | Zombie | 1200 | 1200 | 1400 | 1400 | KEEP | searcher/recruiter: raising it above 1500 would stop these cards from finding each other | - | 14, 19R |
| 1098 | 1531 | Dark Scorpion Burglars | DARK | Warrior | 1000 | **1600** | 1000 | 1000 | CHANGE | weak or conditional effect: brought up to the floor | - | 14, 19 |
| 1099 | 1532 | Don Zaloog | DARK | Warrior | 1400 | 1400 | 1500 | 1500 | MANUAL | below 1600 on purpose: the effect is the point | - | 14R, 19R |
| 1112 | 156C | Newdoria | DARK | Fiend | 1200 | 1200 | 800 | 800 | MANUAL | below 1600 on purpose: the effect is the point | - | 15 |
| 1119 | 1587 | Gravekeeper's Guard | DARK | Spellcaster | 1000 | 1000 | 1900 | 1900 | MANUAL | below 1600 on purpose: the effect is the point | - | 16 |
| 1120 | 1588 | Gravekeeper's Spear Soldier | DARK | Spellcaster | 1500 | **1600** | 1000 | 1000 | CHANGE | weak or conditional effect: brought up to the floor | - | 16 |

### Level 4 Fusion Monsters (3)

| No. | ID | Name | Attr. | Type | ATK now | ATK new | DEF now | DEF new | Class | Reason | Fusion | Packs |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 43 | 0FD1 | Karbonala Warrior | EARTH | Warrior | 1500 | 1500 | 1200 | 1200 | MANUAL | Fusion Monster: compare with its materials | - | 2 |
| 113 | 1019 | Kamionwizard | DARK | Spellcaster | 1300 | 1300 | 1100 | 1100 | MANUAL | Fusion Monster: compare with its materials | - | 14 |
| 165 | 104E | Darkfire Dragon | DARK | Dragon | 1500 | 1500 | 1250 | 1250 | MANUAL | Fusion Monster: compare with its materials | - | 1 |

### Slots used by our own cards

Not reviewed: the player sees our card, not the original.

| No. | Original | Now |
|---|---|---|
| 44 | Rogue Doll | Ember Fox |
| 55 | Giant Flea | Moss Golem |
| 77 | Grappler | Lantern Jelly |
| 134 | Witty Phantom | Volt Manta |
| 225 | Rare Fish | Tidal Sovereign |
| 266 | Mavelus | Tempest Sky Sovereign |
| 780 | Sorcerer of the Doomed | Guardian of the Last Light |
| 894 | The Illusory Gentleman | Abyssal Collector |
