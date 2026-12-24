# WCT2004: the original opponent decks

Built by the ROM's own deck routine (`0x08074818`) in a CPU emulator, from the original ROM and from 0.12.0. No external deck lists were used.

* **Own cards** are the duelist's list in the ROM (table `0x08C483EC`). 0.12.0 did not change them. **Fillers** complete a deck to 40 from three shared monster lists.
* In 0.12.0 those shared lists hold the same cards, re-sorted by the new ATK, so fillers differ from the original ROM. Both are given.
* **Difficulty Level** 1-6 is the game's duel tier 0-5. **Guess factor** is (number + 5) / 8: how the computer values your face-down monster in one of its checks; its main battle check caps it at the true DEF.
* **Strategy flag** (`0x020154F4`): 1 = the "careful" set of Spell decisions, used from number 11 on; 0x200 = the Exodia plan. No other AI setting per deck was found.
* **Copy limits:** the deck check at `0x08085758` only tests 40-60 main cards and at most 20 Fusion cards. The table of limited cards was **not found**, see the audit.
* **`0x12D1`:** Marik's and Shadi's lists each name this ID. No card record has it, so the game leaves it out. Marik therefore has 44 cards, not 45; in Shadi's deck a filler takes its place.

| No. | Duelist | Level | Main + Fusion | Own cards | Fillers | Avg. ATK original | Avg. ATK 0.12.0 | Guess factor | Strategy flag |
|---|---|---|---|---|---|---|---|---|---|
| 1 | Tea Gardner | 1 | 40+2 | 24 | 18 | 775 | 913 | x0.75 | 0x0 |
| 2 | Tristan Taylor | 1 | 40+0 | 7 | 33 | 879 | 1044 | x0.88 | 0x0 |
| 3 | Ryou Bakura | 1 | 40+0 | 18 | 22 | 994 | 1140 | x1.00 | 0x0 |
| 4 | Trusdale | 1 | 40+0 | 33 | 7 | 858 | 933 | x1.12 | 0x200 |
| 5 | Yugi Muto | 1 | 40+0 | 26 | 14 | 1096 | 1191 | x1.25 | 0x0 |
| 6 | Rex Raptor | 2 | 40+1 | 17 | 24 | 1156 | 1376 | x1.38 | 0x0 |
| 7 | Espa Roba | 2 | 40+0 | 16 | 24 | 1075 | 1304 | x1.50 | 0x0 |
| 8 | Weevil Underwood | 2 | 40+0 | 31 | 9 | 1026 | 1190 | x1.62 | 0x0 |
| 9 | Bonz | 2 | 40+0 | 29 | 11 | 1328 | 1548 | x1.75 | 0x0 |
| 10 | Mako Tsunami | 2 | 40+0 | 26 | 14 | 1338 | 1607 | x1.88 | 0x0 |
| 11 | Mai Valentine | 3 | 40+0 | 34 | 6 | 1582 | 1881 | x2.00 | 0x1 |
| 12 | Bandit Keith | 3 | 40+0 | 33 | 7 | 1814 | 2032 | x2.12 | 0x1 |
| 13 | Joey Wheeler | 3 | 41+2 | 43 | 0 | 1787 | 1825 | x2.25 | 0x1 |
| 14 | Maximillion Pegasus | 3 | 40+1 | 41 | 0 | 1414 | 1414 | x2.38 | 0x1 |
| 15 | Arkana (Ghoul) | 4 | 40+0 | 30 | 10 | 1637 | 1927 | x2.50 | 0x1 |
| 16 | Rare Hunter (Ghoul) | 4 | 45+0 | 45 | 0 | 564 | 564 | x2.62 | 0x201 |
| 17 | Umbra & Lumis (Ghoul) | 4 | 40+0 | 34 | 6 | 1598 | 1720 | x2.75 | 0x1 |
| 18 | Strings (Ghoul) | 4 | 40+0 | 26 | 14 | 1572 | 1764 | x2.88 | 0x1 |
| 19 | Odion (Ghoul) | 4 | 47+0 | 47 | 0 | 1288 | 1288 | x3.00 | 0x1 |
| 20 | Ishizu Ishtar | 5 | 40+1 | 37 | 4 | 1325 | 1446 | x3.12 | 0x1 |
| 21 | Marik Ishtar | 5 | 44+0 | 44 | 0 | 1207 | 1226 | x3.25 | 0x1 |
| 22 | Seto Kaiba | 5 | 44+2 | 46 | 0 | 2035 | 2035 | x3.38 | 0x1 |
| 23 | Shadi | 5 | 40+0 | 36 | 4 | 1639 | 1718 | x3.50 | 0x1 |
| 24 | Simon | 6 | 44+0 | 44 | 0 | 1152 | 1152 | x3.62 | 0x1 |
| 25 | Yami Bakura | 6 | 42+0 | 42 | 0 | 1558 | 1558 | x3.75 | 0x1 |
| 26 | Yami Marik | 6 | 44+0 | 44 | 0 | 706 | 739 | x3.88 | 0x1 |
| 27 | Duel Computer | 6 | 44+2 | 46 | 0 | 1904 | 1904 | x4.00 | 0x1 |
| 28 | Yami Yugi | 6 | 45+0 | 45 | 0 | 2178 | 2228 | x4.12 | 0x1 |
| 29 | Ghouls | special | none | - | - | - | - | - | - |

Number 29 is an entry of the campaign list that leads to one of the special opponents. It has no deck.

## 1. Tea Gardner

Theme: Fairies and healing. Level 1, 40 main and 2 Fusion cards. Stats are those of 0.12.0.

### Complete deck in 0.12.0

**Monsters (30):** 1x Stone D. (7★ 2400/2300), 2x Marie the Fallen One (5★ 2200/2100), 1x Metal Guardian (5★ 2100/2400), 1x Queen Bird (5★ 2100/2350), 1x Shapesnatch (5★ 2100/2300), 1x Fire Princess (4★ 1300/1500), 3x The Forgiving Maiden (4★ 850/2000), 1x Spherous Lady (3★ 400/1400), 3x Nimble Momonga (2★ 1000/100), 1x Haniwa (2★ 500/500), 1x Masked Clown (2★ 500/700), 1x Mech Mole Zombie (2★ 500/400), 1x Mystery Hand (2★ 500/500), 1x Tentacle Plant (2★ 500/600), 1x The Melting Red Shadow (2★ 500/700), 1x Tomozaurus (2★ 500/400), 1x White Dolphin (2★ 500/400), 1x Turu-Purun (2★ 450/500), 1x Air Marmot of Nefariousness (2★ 400/600), 1x Flame Viper (2★ 400/450), 1x Psychic Kappa (2★ 400/1000), 3x Kiseitai (2★ 300/800), 1x Shadow Specter (1★ 500/200).

**Spells (4):** 1x Fusion Sage, 1x Mage Power, 1x Polymerization, 1x United We Stand.

**Traps (6):** 1x Enchanted Javelin, 1x Gift of The Mystical Elf, 3x Numinous Healer, 1x Solemn Wishes.

**Fusion Deck (2):** 2x St. Joan (7★ 2800/2000).

**Fillers in 0.12.0:** 1x Flame Viper, 1x Air Marmot of Nefariousness, 1x Psychic Kappa, 1x Spherous Lady, 1x Turu-Purun, 1x Shadow Specter, 1x White Dolphin, 1x Mech Mole Zombie, 1x Tomozaurus, 1x Haniwa, 1x Mystery Hand, 1x Tentacle Plant, 1x Masked Clown, 1x The Melting Red Shadow, 1x Shapesnatch, 1x Metal Guardian, 1x Queen Bird, 1x Stone D..

**Fillers in the original ROM instead:** 1x Pot the Trick, 1x Flame Viper, 1x Air Marmot of Nefariousness, 1x Psychic Kappa, 1x Turu-Purun, 1x Spherous Lady, 1x Shadow Specter, 1x Robolady, 1x White Dolphin, 1x Mech Mole Zombie, 1x Tomozaurus, 1x Haniwa, 1x Mystery Hand, 1x Tentacle Plant, 1x Queen Bird, 1x Illusionist Faceless Mage, 1x Sand Stone, 1x Stone D..

## 2. Tristan Taylor

Theme: Equip Cards. Level 1, 40 main and 0 Fusion cards. Stats are those of 0.12.0.

### Complete deck in 0.12.0

**Monsters (34):** 1x Mikazukinoyaiba (7★ 2400/2350), 1x Stone D. (7★ 2400/2300), 1x Hyozanryu (7★ 2100/2800), 1x Bolt Escargot (5★ 2150/2200), 1x Sand Stone (5★ 2150/2250), 1x Tatsunootoshigo (5★ 2150/2250), 1x 30,000-Year White Turtle (5★ 2100/2400), 1x Illusionist Faceless Mage (5★ 2100/2400), 1x Spirit of the Mountain (5★ 2100/2300), 1x Goblin Attack Force (4★ 2300/0), 1x Earthbound Spirit (4★ 500/2000), 1x Prevent Rat (4★ 500/2000), 1x Green Phantom King (3★ 500/1600), 1x Candle of Fate (2★ 600/600), 1x Curtain of the Dark Ones (2★ 600/500), 1x Droll Bird (2★ 600/500), 1x Eyearmor (2★ 600/500), 1x Fiend's Hand (2★ 600/600), 1x Ganigumo (2★ 600/800), 1x Hinotama Soul (2★ 600/500), 1x Hitodenchak (2★ 600/700), 1x LaLa Li-oon (2★ 600/600), 1x Madjinn Gunn (2★ 600/800), 1x Petit Dragon (2★ 600/700), 1x Phantom Ghost (2★ 600/800), 1x Weather Control (2★ 600/400), 1x Zarigun (2★ 600/700), 1x Flame Dancer (2★ 550/450), 1x Korogashi (2★ 550/400), 1x Wretched Ghost of the Attic (2★ 550/400), 1x Basic Insect (2★ 500/700), 1x Dig Beak (2★ 500/800), 1x Embryonic Beast (2★ 500/750), 1x The Melting Red Shadow (2★ 500/700).

**Spells (6):** 1x Axe of Despair, 1x Black Pendant, 1x Horn of the Unicorn, 1x Mage Power, 1x Sword of Deep-Seated, 1x United We Stand.

**Fillers in 0.12.0:** 1x The Melting Red Shadow, 1x Basic Insect, 1x Embryonic Beast, 1x Dig Beak, 1x Green Phantom King, 1x Prevent Rat, 1x Earthbound Spirit, 1x Wretched Ghost of the Attic, 1x Korogashi, 1x Flame Dancer, 1x Weather Control, 1x Hinotama Soul, 1x Droll Bird, 1x Eyearmor, 1x Curtain of the Dark Ones, 1x Candle of Fate, 1x LaLa Li-oon, 1x Fiend's Hand, 1x Zarigun, 1x Hitodenchak, 1x Petit Dragon, 1x Ganigumo, 1x Madjinn Gunn, 1x Phantom Ghost, 1x Illusionist Faceless Mage, 1x 30,000-Year White Turtle, 1x Spirit of the Mountain, 1x Sand Stone, 1x Tatsunootoshigo, 1x Bolt Escargot, 1x Stone D., 1x Hyozanryu, 1x Mikazukinoyaiba.

**Fillers in the original ROM instead:** 1x Tentacle Plant, 1x Masked Clown, 1x The Melting Red Shadow, 1x Basic Insect, 1x Embryonic Beast, 1x Dig Beak, 1x M-Warrior #2, 1x Wretched Ghost of the Attic, 1x Korogashi, 1x Flame Dancer, 1x Swordsman of Landstar, 1x Wing Egg Elf, 1x Green Phantom King, 1x Weather Control, 1x Hinotama Soul, 1x Droll Bird, 1x Eyearmor, 1x Curtain of the Dark Ones, 1x Candle of Fate, 1x LaLa Li-oon, 1x Fiend's Hand, 1x Zarigun, 1x Hitodenchak, 1x Petit Dragon, 1x Leo Wizard, 1x 30,000-Year White Turtle, 1x Spirit of the Mountain, 1x Tatsunootoshigo, 1x Bolt Escargot, 1x Misairuzame, 1x Stone D., 1x Hyozanryu, 1x Mikazukinoyaiba.

## 3. Ryou Bakura

Theme: Equip Cards on Maha Vailo. Level 1, 40 main and 0 Fusion cards. Stats are those of 0.12.0.

### Complete deck in 0.12.0

**Monsters (26):** 1x Mikazukinoyaiba (7★ 2400/2350), 1x Hyozanryu (7★ 2100/2800), 1x Bolt Escargot (5★ 2150/2200), 1x Misairuzame (5★ 2150/2250), 1x Tatsunootoshigo (5★ 2150/2250), 1x Winged Egg of New Life (5★ 2150/2250), 1x Slate Warrior (4★ 1900/400), 3x Maha Vailo (4★ 1600/1400), 1x Ancient Tree of Enlightenment (3★ 600/1500), 1x Saggi the Dark Clown (3★ 600/1500), 1x Frog the Jam (2★ 700/500), 1x Sectarian of Secrets (2★ 700/500), 1x Boo Koo (2★ 650/500), 1x Candle of Fate (2★ 600/600), 1x Curtain of the Dark Ones (2★ 600/500), 1x Fiend's Hand (2★ 600/600), 1x Ganigumo (2★ 600/800), 1x Hitodenchak (2★ 600/700), 1x LaLa Li-oon (2★ 600/600), 1x Lucky Trinket (2★ 600/800), 1x Madjinn Gunn (2★ 600/800), 1x Petit Dragon (2★ 600/700), 1x Phantom Ghost (2★ 600/800), 1x Zarigun (2★ 600/700).

**Spells (14):** 3x Axe of Despair, 3x Black Pendant, 3x Horn of the Unicorn, 1x Mage Power, 3x Sword of Deep-Seated, 1x United We Stand.

**Fillers in 0.12.0:** 1x Curtain of the Dark Ones, 1x Candle of Fate, 1x LaLa Li-oon, 1x Fiend's Hand, 1x Zarigun, 1x Hitodenchak, 1x Petit Dragon, 1x Ganigumo, 1x Madjinn Gunn, 1x Phantom Ghost, 1x Lucky Trinket, 1x Ancient Tree of Enlightenment, 1x Saggi the Dark Clown, 1x Boo Koo, 1x Frog the Jam, 1x Sectarian of Secrets, 1x Tatsunootoshigo, 1x Bolt Escargot, 1x Misairuzame, 1x Winged Egg of New Life, 1x Hyozanryu, 1x Mikazukinoyaiba.

**Fillers in the original ROM instead:** 1x Hinotama Soul, 1x Droll Bird, 1x Eyearmor, 1x Curtain of the Dark Ones, 1x Candle of Fate, 1x LaLa Li-oon, 1x Fiend's Hand, 1x Zarigun, 1x Hitodenchak, 1x Petit Dragon, 1x Prevent Rat, 1x Earthbound Spirit, 1x Ganigumo, 1x Madjinn Gunn, 1x Phantom Ghost, 1x Lucky Trinket, 1x Bolt Escargot, 1x Misairuzame, 1x Winged Egg of New Life, 1x Steel Ogre Grotto #1, 1x Hyozanryu, 1x Mikazukinoyaiba.

## 4. Trusdale

Theme: Exodia with one copy of each piece. Level 1, 40 main and 0 Fusion cards. Stats are those of 0.12.0.

### Complete deck in 0.12.0

**Monsters (18):** 1x Blue-Eyes White Dragon (8★ 3000/2500), 1x Steel Ogre Grotto #1 (5★ 2150/2300), 2x Mystic Tomato (4★ 1400/1100), 1x Witch of the Black Forest (4★ 1100/1200), 1x Exodia the Forbidden One (3★ 1000/1000), 1x Sangan (3★ 1000/600), 1x Penguin Soldier (2★ 750/500), 1x Fire Reaper (2★ 700/500), 1x Frog the Jam (2★ 700/500), 1x Hourglass of Life (2★ 700/600), 1x Sectarian of Secrets (2★ 700/500), 1x Serpent Marauder (2★ 700/600), 1x Wicked Mirror (2★ 700/600), 1x Left Arm of the Forbidden One (1★ 200/300), 1x Left Leg of the Forbidden One (1★ 200/300), 1x Right Arm of the Forbidden One (1★ 200/300), 1x Right Leg of the Forbidden One (1★ 200/300).

**Spells (9):** 1x Change of Heart, 1x Dark Hole, 1x Graceful Charity, 1x Monster Reborn, 1x Pot of Greed, 1x Premature Burial, 1x Raigeki, 1x Swords of Revealing Light, 1x Upstart Goblin.

**Traps (13):** 1x Backup Soldier, 1x Call Of The Haunted, 3x Jar of Greed, 1x Mirror Force, 2x Negate Attack, 2x Torrential Tribute, 3x Trap Hole.

**Fillers in 0.12.0:** 1x Frog the Jam, 1x Sectarian of Secrets, 1x Fire Reaper, 1x Serpent Marauder, 1x Wicked Mirror, 1x Hourglass of Life, 1x Steel Ogre Grotto #1.

**Fillers in the original ROM instead:** 1x Phantom Ghost, 1x Lucky Trinket, 1x Petit Angel, 1x Genin, 1x Monster Egg, 1x Dark Prisoner, 1x Giant Turtle Who Feeds on Flames.

## 5. Yugi Muto

Theme: Classic all-round deck. Level 1, 40 main and 0 Fusion cards. Stats are those of 0.12.0.

### Complete deck in 0.12.0

**Monsters (23):** 1x Mikazukinoyaiba (7★ 2400/2350), 2x Summoned Skull (6★ 2500/2150), 1x Gatekeeper (5★ 2150/2300), 1x Megasonic Eye (5★ 2150/2300), 2x Gemini Elf (4★ 1900/900), 1x Witch of the Black Forest (4★ 1100/1200), 1x Flying Fish (4★ 800/500), 1x Sleeping Lion (4★ 700/1700), 1x Sangan (3★ 1000/600), 1x Happy Lover (2★ 800/500), 1x Kagemusha of the Blue Flame (2★ 800/400), 1x Mechaleon (2★ 800/600), 1x Meda Bat (2★ 800/400), 1x The Wandering Doomed (2★ 800/600), 1x Abyss Flower (2★ 750/400), 1x Cyber Commander (2★ 750/700), 1x Mega Thunderball (2★ 750/600), 1x Penguin Soldier (2★ 750/500), 1x Mystical Capture Chain (2★ 700/700), 1x Magician of Faith (1★ 300/400), 1x Sinister Serpent (1★ 300/250).

**Spells (9):** 1x Change of Heart, 1x Dark Hole, 1x Harpie's Feather Duster, 1x Monster Reborn, 1x Pot of Greed, 1x Premature Burial, 1x Raigeki, 1x Snatch Steal, 1x Swords of Revealing Light.

**Traps (8):** 1x Call Of The Haunted, 1x Magic Cylinder, 2x Magic Jammer, 1x Mirror Force, 1x Royal Decree, 2x Trap Hole.

**Fillers in 0.12.0:** 1x Mystical Capture Chain, 1x Sleeping Lion, 1x Abyss Flower, 1x Mega Thunderball, 1x Cyber Commander, 1x Meda Bat, 1x Kagemusha of the Blue Flame, 1x Flying Fish, 1x Happy Lover, 1x The Wandering Doomed, 1x Mechaleon, 1x Gatekeeper, 1x Megasonic Eye, 1x Mikazukinoyaiba.

**Fillers in the original ROM instead:** 1x Sectarian of Secrets, 1x Fire Reaper, 1x Serpent Marauder, 1x Wicked Mirror, 1x Hourglass of Life, 1x Meotoko, 1x Kaminarikozou, 1x Phantom Dewan, 1x Firegrass, 1x Wings of Wicked Flame, 1x Winged Cleaver, 1x Void Serpent, 1x Morinphen, 1x Mikazukinoyaiba.

## 6. Rex Raptor

Theme: Dinosaurs. Level 2, 40 main and 1 Fusion cards. Stats are those of 0.12.0.

### Complete deck in 0.12.0

**Monsters (34):** 1x Launcher Spider (7★ 2400/2500), 1x Mikazukinoyaiba (7★ 2400/2350), 1x Megazowler (6★ 2300/2400), 1x Sword Arm of Dragon (6★ 2300/2400), 1x Leo Wizard (5★ 2200/2150), 1x Ocubeam (5★ 2200/2250), 1x Saber Slasher (5★ 2200/2200), 1x Zanki (5★ 2200/2250), 3x Crawling Dragon #2 (4★ 1700/1200), 2x Mad Sword Beast (4★ 1700/1200), 3x Two-Headed King Rex (4★ 1700/1200), 1x Armored Starfish (4★ 850/1400), 1x Blocker (4★ 850/1800), 1x Humanoid Slime (4★ 800/2000), 1x Mystical Elf (4★ 800/2000), 1x Protector of the Throne (4★ 800/1500), 1x Spirit of the Harp (4★ 800/2000), 1x Toon Alligator (4★ 800/1600), 1x Dharma Cannon (2★ 900/500), 1x Hurricail (2★ 900/200), 1x Laughing Flower (2★ 900/500), 1x Souls of the Forgotten (2★ 900/200), 1x Yamatano Dragon Scroll (2★ 900/300), 1x Fire Eye (2★ 800/600), 1x Kageningen (2★ 800/600), 1x Man Eater (2★ 800/600), 1x Man-Eating Plant (2★ 800/600), 1x Midnight Fiend (2★ 800/600), 1x Mushroom Man (2★ 800/600).

**Spells (6):** 1x Change of Heart, 1x Dark Hole, 1x Polymerization, 1x Raigeki, 1x Snatch Steal, 1x Swords of Revealing Light.

**Fusion Deck (1):** 1x Bracchio-raidus (6★ 2400/2350).

**Fillers in 0.12.0:** 1x Midnight Fiend, 1x Fire Eye, 1x Man Eater, 1x Kageningen, 1x Man-Eating Plant, 1x Mushroom Man, 1x Protector of the Throne, 1x Toon Alligator, 1x Humanoid Slime, 1x Spirit of the Harp, 1x Mystical Elf, 1x Armored Starfish, 1x Blocker, 1x Souls of the Forgotten, 1x Hurricail, 1x Yamatano Dragon Scroll, 1x Dharma Cannon, 1x Laughing Flower, 1x Leo Wizard, 1x Saber Slasher, 1x Zanki, 1x Ocubeam, 1x Mikazukinoyaiba, 1x Launcher Spider.

**Fillers in the original ROM instead:** 1x Mystical Capture Chain, 1x The Drdek, 1x Gate Deeg, 1x Turtle Raccoon, 1x Djinn the Watcher of the Wind, 1x Graveyard and the Hand of Invitation, 1x Battle Warrior, 1x Abyss Flower, 1x Mega Thunderball, 1x One-Eyed Shield Dragon, 1x Armaill, 1x Spiked Snail, 1x Cyber Commander, 1x Tenderness, 1x Rock Ogre Grotto #2, 1x Kumootoko, 1x Obese Marmot of Nefariousness, 1x Meda Bat, 1x Megasonic Eye, 1x Trent, 1x Hercules Beetle, 1x Ocubeam, 1x Mikazukinoyaiba, 1x Launcher Spider.

## 7. Espa Roba

Theme: Spying on hands, Jinzo. Level 2, 40 main and 0 Fusion cards. Stats are those of 0.12.0.

### Complete deck in 0.12.0

**Monsters (28):** 1x Launcher Spider (7★ 2400/2500), 1x Ryu-Ran (7★ 2400/2600), 1x Jinzo (6★ 2400/1500), 1x Ocubeam (5★ 2200/2250), 1x Rainbow Marine Mermaid (5★ 2200/2250), 1x Togex (5★ 2200/2300), 1x Yamadron (5★ 2200/2300), 1x Witch of the Black Forest (4★ 1100/1200), 1x Golgoil (4★ 900/1600), 1x Temple of Skulls (4★ 900/1300), 1x Armaill (3★ 1100/1300), 1x One-Eyed Shield Dragon (3★ 1100/1300), 1x Bio Plant (3★ 1000/1300), 1x Dark Prisoner (3★ 1000/1000), 1x Lightning Conger (3★ 1000/750), 1x M-Warrior #2 (3★ 1000/1000), 1x Mountain Warrior (3★ 1000/1000), 1x Robolady (3★ 1000/900), 2x Sangan (3★ 1000/600), 1x Swordsman of Landstar (3★ 1000/1200), 1x Wing Egg Elf (3★ 1000/1300), 1x Dharma Cannon (2★ 900/500), 1x Doron (2★ 900/500), 1x Hurricail (2★ 900/200), 1x Laughing Flower (2★ 900/500), 1x Souls of the Forgotten (2★ 900/200), 1x Yamatano Dragon Scroll (2★ 900/300).

**Spells (6):** 1x Change of Heart, 1x Dark Hole, 1x Monster Reborn, 1x Raigeki, 1x Snatch Steal, 1x Swords of Revealing Light.

**Traps (6):** 3x Light of Intervention, 3x Shadow of Eyes.

**Fillers in 0.12.0:** 1x Souls of the Forgotten, 1x Hurricail, 1x Yamatano Dragon Scroll, 1x Dharma Cannon, 1x Laughing Flower, 1x Doron, 1x Temple of Skulls, 1x Golgoil, 1x Lightning Conger, 1x Robolady, 1x M-Warrior #2, 1x Swordsman of Landstar, 1x Wing Egg Elf, 1x Dark Prisoner, 1x Mountain Warrior, 1x Bio Plant, 1x One-Eyed Shield Dragon, 1x Armaill, 1x Ocubeam, 1x Rainbow Marine Mermaid, 1x Yamadron, 1x Togex, 1x Launcher Spider, 1x Ryu-Ran.

**Fillers in the original ROM instead:** 1x Tenderness, 1x Rock Ogre Grotto #2, 1x Kumootoko, 1x Obese Marmot of Nefariousness, 1x Meda Bat, 1x Kagemusha of the Blue Flame, 1x Sleeping Lion, 1x Lunar Queen Elzaim, 1x Flying Fish, 1x Happy Lover, 1x The Wandering Doomed, 1x Mechaleon, 1x Yashinoki, 1x Midnight Fiend, 1x Fire Eye, 1x Man Eater, 1x Kageningen, 1x Man-Eating Plant, 1x Ocubeam, 1x Rainbow Marine Mermaid, 1x Spike Seadra, 1x Machine Attacker, 1x Launcher Spider, 1x Ryu-Ran.

## 8. Weevil Underwood

Theme: Insects with FLIP effects. Level 2, 40 main and 0 Fusion cards. Stats are those of 0.12.0.

### Complete deck in 0.12.0

**Monsters (25):** 2x Empress Mantis (6★ 2400/2150), 1x Metal Fish (5★ 2200/2350), 2x Jirai Gumo (4★ 2200/100), 1x Island Turtle (4★ 1100/2000), 1x Witch of the Black Forest (4★ 1100/1200), 1x Petit Angel (3★ 1200/900), 1x Armaill (3★ 1100/1300), 1x Kumootoko (3★ 1100/1400), 1x One-Eyed Shield Dragon (3★ 1100/1300), 1x Rock Ogre Grotto #2 (3★ 1100/1400), 1x Spiked Snail (3★ 1100/1300), 1x Tenderness (3★ 1100/1400), 3x 4-Starred Ladybug of Doom (3★ 1000/1200), 1x Sangan (3★ 1000/600), 3x Needle Worm (2★ 750/600), 1x Penguin Soldier (2★ 750/500), 3x Man-Eater Bug (2★ 450/600).

**Spells (8):** 1x Change of Heart, 1x Dark Hole, 1x Graceful Charity, 1x Monster Reborn, 1x Pot of Greed, 1x Premature Burial, 1x Raigeki, 1x Swords of Revealing Light.

**Traps (7):** 1x Call Of The Haunted, 1x Mirror Force, 2x Torrential Tribute, 3x Trap Hole.

**Fillers in 0.12.0:** 1x One-Eyed Shield Dragon, 1x Armaill, 1x Spiked Snail, 1x Tenderness, 1x Rock Ogre Grotto #2, 1x Kumootoko, 1x Island Turtle, 1x Petit Angel, 1x Metal Fish.

**Fillers in the original ROM instead:** 1x Kageningen, 1x Man-Eating Plant, 1x Mushroom Man, 1x The Furious Sea King, 1x The Shadow Who Controls the Dark, 1x Nemuriko, 1x Kurama, 1x Science Soldier, 1x Crawling Dragon.

## 9. Bonz

Theme: Fiends with Equip Cards. Level 2, 40 main and 0 Fusion cards. Stats are those of 0.12.0.

### Complete deck in 0.12.0

**Monsters (23):** 1x Ryu-Ran (7★ 2400/2600), 2x Summoned Skull (6★ 2500/2150), 1x Crawling Dragon (5★ 2250/2150), 1x Machine Attacker (5★ 2250/2150), 1x Slate Warrior (4★ 1900/400), 3x La Jinn the Mystical Genie of the Lamp (4★ 1800/1000), 2x The Bistro Butcher (4★ 1800/1000), 1x Aqua Madoor (4★ 1200/2000), 2x Witch of the Black Forest (4★ 1100/1200), 1x Djinn the Watcher of the Wind (3★ 1300/900), 1x Graveyard and the Hand of Invitation (3★ 1300/900), 1x The Drdek (3★ 1300/800), 1x Turtle Raccoon (3★ 1300/900), 1x Job-Change Mirror (3★ 1200/1300), 1x Rock Ogre Grotto #1 (3★ 1200/1200), 1x Wood Clown (3★ 1200/1200), 2x Magician of Faith (1★ 300/400).

**Spells (14):** 2x Axe of Despair, 2x Black Pendant, 1x Dark Hole, 2x Gravekeeper's Servant, 1x Monster Reborn, 2x Mystical Space Typhoon, 1x Premature Burial, 1x Raigeki, 2x Tribute to The Doomed.

**Traps (3):** 1x Magic Cylinder, 1x Mirror Force, 1x Ring of Destruction.

**Fillers in 0.12.0:** 1x Wood Clown, 1x Rock Ogre Grotto #1, 1x Job-Change Mirror, 1x Aqua Madoor, 1x The Drdek, 1x Turtle Raccoon, 1x Djinn the Watcher of the Wind, 1x Graveyard and the Hand of Invitation, 1x Machine Attacker, 1x Crawling Dragon, 1x Ryu-Ran.

**Fillers in the original ROM instead:** 1x Mystical Sheep #2, 1x Fairywitch, 1x Arlownay, 1x Monsturtle, 1x Larvas, 1x Boneheimer, 1x Stone Armadiller, 1x Hyo, 1x Ill Witch, 1x Stone Ogre Grotto, 1x Ryu-Ran.

## 10. Mako Tsunami

Theme: Fish and Umi. Level 2, 40 main and 0 Fusion cards. Stats are those of 0.12.0.

### Complete deck in 0.12.0

**Monsters (30):** 1x Ryu-Ran (7★ 2400/2600), 2x Amphibian Beast (6★ 2400/2300), 1x Hunter Spider (5★ 2250/2150), 1x Octoberser (5★ 2250/2150), 3x The Legendary Fisherman (5★ 2250/2150), 3x 7 Colored Fish (4★ 1800/800), 3x Giant Red Seasnake (4★ 1800/800), 1x The Dragon dwelling in the Cave (4★ 1300/2000), 1x The Gross Ghost of Fled Dreams (4★ 1300/1800), 3x Flying Fish (4★ 800/500), 1x Beaked Snake (3★ 1400/900), 1x Kurama (3★ 1400/800), 1x Necrolancer the Timelord (3★ 1400/900), 1x Science Soldier (3★ 1400/800), 1x Synchar (3★ 1400/900), 1x The Furious Sea King (3★ 1400/700), 1x The Shadow Who Controls the Dark (3★ 1400/700), 1x Giant Soldier of Stone (3★ 1300/2000), 1x Clown Zombie (2★ 1350/0), 2x Penguin Soldier (2★ 750/500).

**Spells (5):** 2x A Legendary Ocean, 1x Raigeki, 2x Umi.

**Traps (5):** 2x Tornado Wall, 3x Torrential Tribute.

**Fillers in 0.12.0:** 1x The Gross Ghost of Fled Dreams, 1x The Dragon dwelling in the Cave, 1x Giant Soldier of Stone, 1x Clown Zombie, 1x The Furious Sea King, 1x The Shadow Who Controls the Dark, 1x Kurama, 1x Science Soldier, 1x Beaked Snake, 1x Synchar, 1x Necrolancer the Timelord, 1x Octoberser, 1x Hunter Spider, 1x Ryu-Ran.

**Fillers in the original ROM instead:** 1x Souls of the Forgotten, 1x Hurricail, 1x Protector of the Throne, 1x Muse-A, 1x Yamatano Dragon Scroll, 1x Toon Alligator, 1x Roboyarou, 1x Dharma Cannon, 1x Laughing Flower, 1x Doron, 1x Megirus Light, 1x Succubus Knight, 1x Yamadron, 1x Ryu-Ran.

## 11. Mai Valentine

Theme: Harpies. Level 3, 40 main and 0 Fusion cards. Stats are those of 0.12.0.

### Complete deck in 0.12.0

**Monsters (22):** 1x Gaia The Fierce Knight (7★ 2400/2100), 2x Harpie's Pet Dragon (7★ 2400/2500), 3x Harpie Lady Sisters (6★ 2250/2300), 1x Dark Chimera (5★ 2250/2200), 1x Succubus Knight (5★ 2250/2150), 2x Harpie's Brother (4★ 1800/600), 2x Blue-Winged Crown (4★ 1700/1200), 2x Skull Red Bird (4★ 1670/1200), 2x Faith Bird (4★ 1660/1100), 3x Harpie Lady (4★ 1640/1400), 1x Fairywitch (3★ 1450/1000), 1x Mystical Sheep #2 (3★ 1450/1000), 1x Prisman (3★ 1450/1000).

**Spells (12):** 1x Dark Hole, 3x Elegant Egotist, 1x Harpie's Feather Duster, 1x Monster Reborn, 2x Premature Burial, 1x Raigeki, 2x Rising Air Current, 1x Swords of Revealing Light.

**Traps (6):** 2x Aqua Chorus, 1x Mirror Force, 1x Negate Attack, 2x Ring of Destruction.

**Fillers in 0.12.0:** 1x Prisman, 1x Mystical Sheep #2, 1x Fairywitch, 1x Dark Chimera, 1x Succubus Knight, 1x Gaia The Fierce Knight.

**Fillers in the original ROM instead:** 1x Blue-Eyed Silver Zombie, 1x Humanoid Slime, 1x Spirit of the Harp, 1x Ansatsu, 1x Bottom Dweller, 1x Gaia The Fierce Knight.

## 12. Bandit Keith

Theme: Machines and coin tosses. Level 3, 40 main and 0 Fusion cards. Stats are those of 0.12.0.

### Complete deck in 0.12.0

**Monsters (25):** 3x Barrel Dragon (7★ 2600/2200), 1x Zoa (7★ 2600/1900), 1x Gaia The Fierce Knight (7★ 2400/2100), 1x Launcher Spider (7★ 2400/2500), 1x Slot Machine (7★ 2400/2300), 2x Pendulum Machine (6★ 2300/2400), 2x Cyber-Tech Alligator (5★ 2500/2200), 1x Ancient Tool (5★ 2250/2150), 1x Spirit of the Winds (5★ 2250/2150), 2x Mechanicalchaser (4★ 1900/800), 2x Guardian of the Throne Room (4★ 1650/1600), 2x Overdrive (4★ 1600/1500), 2x Oni Tank T-34 (4★ 1400/1700), 1x Blue-Eyed Silver Zombie (3★ 1500/700), 1x Twin Long Rods #1 (3★ 1500/700), 1x Two-Mouth Darkruler (3★ 1500/700), 1x Vishwar Randi (3★ 1500/700).

**Spells (9):** 3x 7 Completed, 1x Change of Heart, 1x Limiter Removal, 1x Monster Reborn, 2x Premature Burial, 1x Snatch Steal.

**Traps (6):** 3x Gamble, 3x Trap Hole.

**Fillers in 0.12.0:** 1x Vishwar Randi, 1x Two-Mouth Darkruler, 1x Twin Long Rods #1, 1x Blue-Eyed Silver Zombie, 1x Spirit of the Winds, 1x Ancient Tool, 1x Gaia The Fierce Knight.

**Fillers in the original ROM instead:** 1x Living Vase, 1x Blocker, 1x Shovel Crusher, 1x Dokuroizo the Grim Reaper, 1x Ancient Tool, 1x Akihiron, 1x Gaia The Fierce Knight.

## 13. Joey Wheeler

Theme: Warriors, dice and Fusions. Level 3, 41 main and 2 Fusion cards. Stats are those of 0.12.0.

### Complete deck in 0.12.0

**Monsters (23):** 1x Red-Eyes B. Dragon (7★ 2400/2000), 3x Summoned Skull (6★ 2500/2150), 1x Jinzo (6★ 2400/1500), 2x Goblin Attack Force (4★ 2300/0), 2x Zombyra the Dark (4★ 2100/500), 1x Panther Warrior (4★ 2000/1600), 3x Spear Dragon (4★ 1900/0), 3x Axe Raider (4★ 1700/1150), 3x Alligator's Sword (4★ 1660/1200), 1x Baby Dragon (3★ 1600/700), 3x Time Wizard (2★ 500/400).

**Spells (15):** 1x Change of Heart, 1x Dark Hole, 1x Fusion Sage, 2x Graceful Charity, 1x Mage Power, 1x Monster Reborn, 2x Polymerization, 2x Premature Burial, 1x Raigeki, 1x Snatch Steal, 1x Swords of Revealing Light, 1x United We Stand.

**Traps (3):** 1x Mirror Force, 2x Ring of Destruction.

**Fusion Deck (2):** 1x Alligator's Sword Dragon (5★ 2250/2200), 1x B. Skull Dragon (9★ 3200/2500).

No fillers: the deck is the same in the original ROM and in 0.12.0.

## 14. Maximillion Pegasus

Theme: Toons, Relinquished. Level 3, 40 main and 1 Fusion cards. Stats are those of 0.12.0.

### Complete deck in 0.12.0

**Monsters (21):** 1x Blue-Eyes Toon Dragon (8★ 3000/2500), 2x Summoned Skull (6★ 2500/2150), 2x Toon Summoned Skull (6★ 2500/2100), 1x Slate Warrior (4★ 1900/400), 3x Vorse Raider (4★ 1900/1200), 3x Toon Mermaid (4★ 1400/1500), 1x Cyber Jar (3★ 900/900), 3x Nimble Momonga (2★ 1000/100), 1x Morphing Jar (2★ 700/600), 1x Sinister Serpent (1★ 300/250), 2x Relinquished (1★ 0/0), 1x Thousand-Eyes Idol (1★ 0/0).

**Spells (11):** 2x Black Illusion Ritual, 1x Change of Heart, 1x Dark Hole, 1x Monster Reborn, 1x Premature Burial, 1x Raigeki, 1x Snatch Steal, 1x Swords of Revealing Light, 2x Toon World.

**Traps (8):** 2x Enchanted Javelin, 1x Magic Cylinder, 1x Mirror Force, 1x Mirror Wall, 2x Numinous Healer, 1x Ring of Destruction.

**Fusion Deck (1):** 1x Thousand-Eyes Restrict (1★ 0/0).

No fillers: the deck is the same in the original ROM and in 0.12.0.

## 15. Arkana

Theme: Dark Magician, triple banned Spells. Level 4, 40 main and 0 Fusion cards. Stats are those of 0.12.0.

### Complete deck in 0.12.0

**Monsters (15):** 3x Dark Magician (7★ 2500/2100), 1x Serpent Night Dragon (7★ 2400/2400), 1x Giant Mech-Soldier (6★ 2300/2350), 1x Neck Hunter (6★ 2300/2350), 1x Battle Steer (5★ 2300/2100), 2x Cannon Soldier (4★ 1400/1300), 1x Aqua Snake (3★ 1550/900), 1x Barrel Lily (3★ 1550/600), 1x Holograh (3★ 1550/700), 1x Little D (3★ 1550/700), 1x Solitude (3★ 1550/1000), 1x Waterdragon Fairy (3★ 1550/700).

**Spells (19):** 3x Change of Heart, 3x Dark Hole, 3x Monster Reborn, 3x Premature Burial, 3x Raigeki, 3x Snatch Steal, 1x Swords of Revealing Light.

**Traps (6):** 1x Call Of The Haunted, 1x Mirror Force, 1x Negate Attack, 3x Ring of Destruction.

**Fillers in 0.12.0:** 1x Aqua Snake, 1x Solitude, 1x Barrel Lily, 1x Little D, 1x Waterdragon Fairy, 1x Holograh, 1x Battle Steer, 1x Giant Mech-Soldier, 1x Neck Hunter, 1x Serpent Night Dragon.

**Fillers in the original ROM instead:** 1x Barrel Lily, 1x Little D, 1x Crimson Avenger, 1x Waterdragon Fairy, 1x Holograh, 1x Lady of Faith, 1x Giant Mech-Soldier, 1x Neck Hunter, 1x Garoozis, 1x Serpent Night Dragon.

## 16. Rare Hunter

Theme: Exodia, three copies of each limb. Level 4, 45 main and 0 Fusion cards. Stats are those of 0.12.0.

### Complete deck in 0.12.0

**Monsters (21):** 1x Mystic Tomato (4★ 1400/1100), 3x Witch of the Black Forest (4★ 1100/1200), 1x Exodia the Forbidden One (3★ 1000/1000), 3x Sangan (3★ 1000/600), 1x Penguin Soldier (2★ 750/500), 3x Left Arm of the Forbidden One (1★ 200/300), 3x Left Leg of the Forbidden One (1★ 200/300), 3x Right Arm of the Forbidden One (1★ 200/300), 3x Right Leg of the Forbidden One (1★ 200/300).

**Spells (14):** 1x Change of Heart, 1x Dark Hole, 3x Graceful Charity, 1x Monster Reborn, 3x Pot of Greed, 1x Raigeki, 1x Swords of Revealing Light, 3x Upstart Goblin.

**Traps (10):** 1x Backup Soldier, 3x Jar of Greed, 1x Mirror Force, 1x Negate Attack, 1x Torrential Tribute, 3x Trap Hole.

No fillers: the deck is the same in the original ROM and in 0.12.0.

## 17. Umbra & Lumis

Theme: Masks and The Masked Beast. Level 4, 40 main and 0 Fusion cards. Stats are those of 0.12.0.

### Complete deck in 0.12.0

**Monsters (22):** 1x The Masked Beast (8★ 3200/1800), 1x Seiyaryu (7★ 2600/2300), 3x Summoned Skull (6★ 2500/2150), 1x Emperor of the Land and Sea (5★ 2300/2150), 1x Mech Bass (5★ 2300/2150), 1x Slate Warrior (4★ 1900/400), 3x Vorse Raider (4★ 1900/1200), 2x Grand Tiki Elder (4★ 1670/800), 1x Invader from Another Dimension (4★ 1610/1400), 1x Inpachi (4★ 1600/1900), 1x Robotic Knight (4★ 1600/1800), 2x Masked Sorcerer (4★ 900/1400), 2x Mask of Darkness (2★ 900/400), 2x Magician of Faith (1★ 300/400).

**Spells (12):** 1x Curse of the Masked Beast, 2x Dark Hole, 1x Mask of Brutality, 3x Monster Reborn, 3x Premature Burial, 2x Raigeki.

**Traps (6):** 1x Magic Cylinder, 2x Mask of Weakness, 1x Mirror Force, 2x Ring of Destruction.

**Fillers in 0.12.0:** 1x Robotic Knight, 1x Inpachi, 1x Invader from Another Dimension, 1x Emperor of the Land and Sea, 1x Mech Bass, 1x Seiyaryu.

**Fillers in the original ROM instead:** 1x Kamakiriman, 1x Gradius, 1x Dark King of the Abyss, 1x Mech Bass, 1x Wing Eagle, 1x Seiyaryu.

## 18. Strings

Theme: Strong Level 4 monsters and Humanoid Slime. Level 4, 40 main and 0 Fusion cards. Stats are those of 0.12.0.

### Complete deck in 0.12.0

**Monsters (29):** 1x Seiyaryu (7★ 2600/2300), 1x Zoa (7★ 2600/1900), 3x Summoned Skull (6★ 2500/2150), 1x Pendulum Machine (6★ 2300/2400), 1x Monster Tamer (5★ 2300/2200), 1x Queen of Autumn Leaves (5★ 2300/2150), 1x Rude Kaiser (5★ 2300/2200), 1x Slate Warrior (4★ 1900/400), 3x Spear Dragon (4★ 1900/0), 3x Vorse Raider (4★ 1900/1200), 1x Moon Envoy (4★ 1630/1000), 1x Dark Rabbit (4★ 1620/1500), 1x Fairy Dragon (4★ 1620/1200), 1x Fiend Reflection #2 (4★ 1620/1400), 1x Key Mace #2 (4★ 1620/1200), 1x Krokodilus (4★ 1620/1200), 1x Sea Kamen (4★ 1620/1300), 1x The Statue of Easter Island (4★ 1620/1400), 3x Humanoid Slime (4★ 800/2000), 2x Magician of Faith (1★ 300/400).

**Spells (8):** 2x Dark Hole, 2x Monster Reborn, 2x Premature Burial, 2x Raigeki.

**Traps (3):** 1x Magic Cylinder, 1x Mirror Force, 1x Ring of Destruction.

**Fillers in 0.12.0:** 1x Key Mace #2, 1x Fairy Dragon, 1x Krokodilus, 1x Sea Kamen, 1x The Statue of Easter Island, 1x Fiend Reflection #2, 1x Dark Rabbit, 1x Moon Envoy, 1x Queen of Autumn Leaves, 1x Pendulum Machine, 1x Monster Tamer, 1x Rude Kaiser, 1x Seiyaryu, 1x Zoa.

**Fillers in the original ROM instead:** 1x Tao the Chanter, 1x Enchanting Mermaid, 1x The 13th Grave, 1x Lesser Dragon, 1x Winged Dragon, Guardian of the Fortress #2, 1x Stone Ghost, 1x Flying Penguin, 1x Master & Expert, 1x Pendulum Machine, 1x Monster Tamer, 1x Rude Kaiser, 1x Sword Arm of Dragon, 1x Seiyaryu, 1x Zoa.

## 19. Odion

Theme: Traps (28 of 47 cards). Level 4, 47 main and 0 Fusion cards. Stats are those of 0.12.0.

### Complete deck in 0.12.0

**Monsters (13):** 2x Summoned Skull (6★ 2500/2150), 1x Slate Warrior (4★ 1900/400), 3x Spear Dragon (4★ 1900/0), 1x Cyber Jar (3★ 900/900), 1x Mask of Darkness (2★ 900/400), 1x Morphing Jar (2★ 700/600), 3x Man-Eater Bug (2★ 450/600), 1x Magician of Faith (1★ 300/400).

**Spells (6):** 2x Dark Hole, 1x Monster Reborn, 1x Premature Burial, 2x Raigeki.

**Traps (28):** 1x Anti Raigeki, 1x Call of the Dark, 1x Call of the Grave, 2x Enchanted Javelin, 1x Fairy Box, 1x Gryphon Wing, 1x Magic Cylinder, 2x Magic Jammer, 2x Magic Thorn, 3x Mirror Force, 1x Negate Attack, 1x Ring of Destruction, 2x Seven Tools of the Bandit, 1x Solemn Judgment, 3x Torrential Tribute, 1x Trap Hole, 1x White Hole, 3x Widespread Ruin.

No fillers: the deck is the same in the original ROM and in 0.12.0.

## 20. Ishizu Ishtar

Theme: Healing with Fire Princess. Level 5, 40 main and 1 Fusion cards. Stats are those of 0.12.0.

### Complete deck in 0.12.0

**Monsters (22):** 1x Gyakutenno Megami (6★ 2300/2400), 2x Marie the Fallen One (5★ 2200/2100), 2x Dark Elf (4★ 2000/800), 3x Dunames Dark Witch (4★ 1800/1050), 1x Lesser Dragon (4★ 1640/1000), 1x Stone Ghost (4★ 1640/1000), 1x Winged Dragon, Guardian of the Fortress #2 (4★ 1640/1000), 2x Cure Mermaid (4★ 1500/800), 3x Fire Princess (4★ 1300/1500), 3x Nimble Momonga (2★ 1000/100), 3x Kiseitai (2★ 300/800).

**Spells (7):** 2x Bright Castle, 1x Dark Hole, 1x Luminous Spark, 1x Monster Reborn, 1x Raigeki, 1x Swords of Revealing Light.

**Traps (11):** 3x Enchanted Javelin, 2x Life Absorbing Machine, 1x Mirror Force, 2x Numinous Healer, 3x Solemn Wishes.

**Fusion Deck (1):** 1x St. Joan (7★ 2800/2000).

**Fillers in 0.12.0:** 1x Lesser Dragon, 1x Winged Dragon, Guardian of the Fortress #2, 1x Stone Ghost, 1x Gyakutenno Megami.

**Fillers in the original ROM instead:** 1x Wow Warrior, 1x Kuwagata Alpha, 1x Water Girl, 1x Meteor Dragon.

## 21. Marik Ishtar

Theme: Discarding and Deck destruction. Level 5, 44 main and 0 Fusion cards. Stats are those of 0.12.0.

### Complete deck in 0.12.0

**Monsters (21):** 2x Summoned Skull (6★ 2500/2150), 1x Slate Warrior (4★ 1900/400), 3x Vorse Raider (4★ 1900/1200), 3x The Bistro Butcher (4★ 1800/1000), 2x White Magical Hat (3★ 1200/700), 1x Cyber Jar (3★ 900/900), 1x Morphing Jar #2 (3★ 800/700), 2x Morphing Jar (2★ 700/600), 3x Man-Eater Bug (2★ 450/600), 3x Magician of Faith (1★ 300/400).

**Spells (14):** 1x Card Destruction, 1x Change of Heart, 1x Dark Hole, 2x Delinquent Duo, 1x Monster Reborn, 2x Mystical Space Typhoon, 2x Premature Burial, 1x Raigeki, 1x Snatch Steal, 2x Tribute to The Doomed.

**Traps (9):** 2x Just Desserts, 1x Magic Cylinder, 2x Magic Jammer, 2x Magic Thorn, 1x Mirror Force, 1x Ring of Destruction.

No fillers: the deck is the same in the original ROM and in 0.12.0.

## 22. Seto Kaiba

Theme: Blue-Eyes and high ATK. Level 5, 44 main and 2 Fusion cards. Stats are those of 0.12.0.

### Complete deck in 0.12.0

**Monsters (20):** 3x Blue-Eyes White Dragon (8★ 3000/2500), 2x Barrel Dragon (7★ 2600/2200), 2x Cyber-Tech Alligator (5★ 2500/2200), 3x Goblin Attack Force (4★ 2300/0), 1x Slate Warrior (4★ 1900/400), 3x Spear Dragon (4★ 1900/0), 3x Vorse Raider (4★ 1900/1200), 1x Cyber-Stein (2★ 700/500), 2x Magician of Faith (1★ 300/400).

**Spells (14):** 1x Dark Hole, 1x Harpie's Feather Duster, 2x Heavy Storm, 1x Megamorph, 3x Monster Reborn, 1x Polymerization, 2x Premature Burial, 3x Raigeki.

**Traps (10):** 1x Call Of The Haunted, 1x Magic Cylinder, 2x Magic Jammer, 1x Mirror Force, 2x Negate Attack, 2x Ring of Destruction, 1x Torrential Tribute.

**Fusion Deck (2):** 2x Blue-Eyes Ultimate Dragon (12★ 4500/3800).

No fillers: the deck is the same in the original ROM and in 0.12.0.

## 23. Shadi

Theme: High ATK, Needle Worm, Chain Energy. Level 5, 40 main and 0 Fusion cards. Stats are those of 0.12.0.

### Complete deck in 0.12.0

**Monsters (14):** 1x Parrot Dragon (5★ 2350/2100), 3x Goblin Attack Force (4★ 2300/0), 1x Slate Warrior (4★ 1900/400), 3x Vorse Raider (4★ 1900/1200), 1x Ancient Lizard Warrior (4★ 1650/1100), 1x Behegon (4★ 1650/1000), 1x Disk Magician (4★ 1650/1000), 3x Needle Worm (2★ 750/600).

**Spells (12):** 3x Black Pendant, 1x Card Destruction, 2x Chain Energy, 1x Change of Heart, 1x Dark Hole, 1x Monster Reborn, 1x Raigeki, 1x Snatch Steal, 1x Swords of Revealing Light.

**Traps (14):** 3x Attack and Receive, 1x Ceasefire, 1x Fairy Box, 1x Magic Cylinder, 1x Magic Thorn, 1x Mirror Force, 1x Negate Attack, 2x Ring of Destruction, 3x Trap Hole.

**Fillers in 0.12.0:** 1x Disk Magician, 1x Behegon, 1x Ancient Lizard Warrior, 1x Parrot Dragon.

**Fillers in the original ROM instead:** 1x Cyber Soldier of Darkworld, 1x Water Omotics, 1x Lord of the Lamp, 1x Curse of Dragon.

## 24. Simon

Theme: Exodia with many draws. Level 6, 44 main and 0 Fusion cards. Stats are those of 0.12.0.

### Complete deck in 0.12.0

**Monsters (20):** 3x Slate Warrior (4★ 1900/400), 3x Spear Dragon (4★ 1900/0), 2x Mystic Tomato (4★ 1400/1100), 3x Witch of the Black Forest (4★ 1100/1200), 1x Exodia the Forbidden One (3★ 1000/1000), 3x Sangan (3★ 1000/600), 1x Penguin Soldier (2★ 750/500), 1x Left Arm of the Forbidden One (1★ 200/300), 1x Left Leg of the Forbidden One (1★ 200/300), 1x Right Arm of the Forbidden One (1★ 200/300), 1x Right Leg of the Forbidden One (1★ 200/300).

**Spells (13):** 1x Change of Heart, 1x Dark Hole, 3x Graceful Charity, 1x Monster Reborn, 3x Pot of Greed, 1x Premature Burial, 1x Raigeki, 1x Swords of Revealing Light, 1x Upstart Goblin.

**Traps (11):** 1x Backup Soldier, 1x Call Of The Haunted, 1x Fairy Box, 3x Jar of Greed, 1x Mirror Force, 2x Negate Attack, 1x Torrential Tribute, 1x Trap Hole.

No fillers: the deck is the same in the original ROM and in 0.12.0.

## 25. Yami Bakura

Theme: Destiny Board, triple banned Spells. Level 6, 42 main and 0 Fusion cards. Stats are those of 0.12.0.

### Complete deck in 0.12.0

**Monsters (12):** 2x Summoned Skull (6★ 2500/2150), 1x Slate Warrior (4★ 1900/400), 3x La Jinn the Mystical Genie of the Lamp (4★ 1800/1000), 2x The Bistro Butcher (4★ 1800/1000), 2x Witch of the Black Forest (4★ 1100/1200), 2x Magician of Faith (1★ 300/400).

**Spells (24):** 2x Axe of Despair, 2x Black Pendant, 3x Dark Hole, 1x Gravekeeper's Servant, 3x Monster Reborn, 2x Mystical Space Typhoon, 1x Premature Burial, 3x Raigeki, 1x Spirit Message "A", 1x Spirit Message "I", 1x Spirit Message "L", 1x Spirit Message "N", 3x Tribute to The Doomed.

**Traps (6):** 1x Destiny Board, 2x Magic Cylinder, 1x Mirror Force, 2x Ring of Destruction.

No fillers: the deck is the same in the original ROM and in 0.12.0.

## 26. Yami Marik

Theme: Deck destruction, Gravekeeper's Servant. Level 6, 44 main and 0 Fusion cards. Stats are those of 0.12.0.

### Complete deck in 0.12.0

**Monsters (18):** 3x White Magical Hat (3★ 1200/700), 1x Cyber Jar (3★ 900/900), 2x Morphing Jar #2 (3★ 800/700), 2x Mask of Darkness (2★ 900/400), 3x Morphing Jar (2★ 700/600), 3x Muka Muka (2★ 600/300), 2x Man-Eater Bug (2★ 450/600), 2x Magician of Faith (1★ 300/400).

**Spells (15):** 1x Card Destruction, 1x Change of Heart, 1x Dark Hole, 2x Delinquent Duo, 3x Gravekeeper's Servant, 1x Harpie's Feather Duster, 1x Infinite Cards, 1x Monster Reborn, 2x Mystical Space Typhoon, 1x Raigeki, 1x Snatch Steal.

**Traps (11):** 1x Call Of The Haunted, 2x Fairy Box, 1x Gravity Bind, 1x Magic Cylinder, 1x Mirror Force, 2x Ring of Destruction, 3x Torrential Tribute.

No fillers: the deck is the same in the original ROM and in 0.12.0.

## 27. Duel Computer

Theme: Highest ATK in every slot. Level 6, 44 main and 2 Fusion cards. Stats are those of 0.12.0.

### Complete deck in 0.12.0

**Monsters (24):** 3x Blue-Eyes White Dragon (8★ 3000/2500), 2x Cyber-Tech Alligator (5★ 2500/2200), 3x Goblin Attack Force (4★ 2300/0), 3x Gemini Elf (4★ 1900/900), 3x Slate Warrior (4★ 1900/400), 3x Spear Dragon (4★ 1900/0), 3x Vorse Raider (4★ 1900/1200), 2x Cyber-Stein (2★ 700/500), 2x Magician of Faith (1★ 300/400).

**Spells (10):** 1x Dark Hole, 1x Harpie's Feather Duster, 2x Heavy Storm, 1x Megamorph, 1x Monster Reborn, 1x Polymerization, 2x Premature Burial, 1x Raigeki.

**Traps (10):** 1x Call Of The Haunted, 1x Magic Cylinder, 2x Magic Jammer, 1x Mirror Force, 2x Negate Attack, 2x Ring of Destruction, 1x Torrential Tribute.

**Fusion Deck (2):** 2x Blue-Eyes Ultimate Dragon (12★ 4500/3800).

No fillers: the deck is the same in the original ROM and in 0.12.0.

## 28. Yami Yugi

Theme: Dark Magicians, triple banned Spells. Level 6, 45 main and 0 Fusion cards. Stats are those of 0.12.0.

### Complete deck in 0.12.0

**Monsters (18):** 3x Magician of Black Chaos (8★ 2800/2600), 3x Dark Magician (7★ 2500/2100), 2x Summoned Skull (6★ 2500/2150), 3x Dark Magician Girl (6★ 2300/2200), 3x Gemini Elf (4★ 1900/900), 3x Slate Warrior (4★ 1900/400), 1x Cyber Jar (3★ 900/900).

**Spells (23):** 3x Change of Heart, 3x Dark Hole, 2x Dark Magic Ritual, 3x Harpie's Feather Duster, 1x Heavy Storm, 1x Mage Power, 3x Monster Reborn, 1x Premature Burial, 3x Raigeki, 1x Snatch Steal, 1x Swords of Revealing Light, 1x United We Stand.

**Traps (4):** 1x Call Of The Haunted, 1x Fairy Box, 1x Magic Cylinder, 1x Mirror Force.

No fillers: the deck is the same in the original ROM and in 0.12.0.
