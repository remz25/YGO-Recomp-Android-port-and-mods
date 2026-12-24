# WCT2004: deck rebalance audit

Read-only audit. No ROM, card, deck, AI or progression data was changed for it.

## Summary

* **0.12.0 is confirmed.** The image I read is byte for byte your ROM plus the released 0.12.0 patch.
* **474 monsters have new stats, 19 cards are ours or have a new effect, 7 have a wider search.** All other proposed effects are not in the game.
* **The main problem is fillers, not old stats.** 17 of 28 decks are completed with random monsters; Tristan has 33 of them.
* **The strongest opponents gained least.** Seven decks did not gain any average ATK (Pegasus, Rare Hunter, Odion, Kaiba, Simon, Yami Bakura, Duel Computer), while others gained up to 299 points. This flattens the difficulty.
* **28 complete decks are proposed**, all checked for size, copies, Fusion, Ritual and searches. **None has been played yet.**

## 1. Current version

| Item | Result | Evidence |
|---|---|---|
| Original ROM | European, SHA-1 `97a2e7cf…9d7a8` | hash |
| 0.12.0 image | SHA-1 `51fe2cc7…247e6b` | equals the ROM plus the patch of commit `35778ac` |
| Released app | 0.12.0, version code 12 | commit `35778ac` |
| Newer work, **not released** | Convergence Championship phases 1-5 committed; Championship decks (phase 6) not finished | git history. It is not part of this audit and does not change campaign decks |

### Active

* **Stats:** 474 monsters of Levels 3-7 (Level 3: 160, Level 4: 142, Level 5: 93, Level 6: 63, Level 7: 16). Other Levels keep their numbers.
* **Search limit 1700** instead of 1500: Sangan, Giant Rat, UFO Turtle, Shining Angel, Mother Grizzly, Flying Kamakiri #1, Mystic Tomato.
* **New cards with effect:** Arcane Suppression, Crimson Avenger, Abyssal Collector, Guardian of the Last Light, Bone Mouse, Clown Zombie, Lord of the Skull Servants.
* **New cards without effect:** Ember Fox, Lantern Jelly, Moss Golem, Volt Manta, Clockwork Owl, Void Serpent.
* **Convergence Monsters, with ATK bonus and arrival effect:** Crimson Flame Emperor, Tidal Sovereign, Ancient Verdant Dragon, Tempest Sky Sovereign, Celestial Radiance, Abyssal Overlord.

### Proposed, not in the ROM

Checked: the text of each Level 7 and 8+ card below is still the original one.

* **Level 7 effects:** Dark Magician, Gaia The Fierce Knight, Thousand Dragon, Red-Eyes B. Dragon, Super War-Lion, Launcher Spider, Stone D., Skull Guardian, Serpent Night Dragon, Chakra, Mikazukinoyaiba, Fortress Whale, Slot Machine, Garnecia Elefantis (Dark Magician exists twice).
* **Level 8 and higher:** Great Moth, Perfectly Ultimate Great Moth, Zera The Mant, Sengenjin, Tri-Horned Dragon, Cosmo Queen, Crab Turtle, Javelin Beetle, Magician of Black Chaos, The Masked Beast, Gate Guardian.
* **Level 1-2:** Harpie Fledgling, Harpie's Messenger, Harpie Songstress, Kattapillar, Silkspinner, Convergence Acolyte, Convergence Adept, Convergence Echo, Prism Slime, Ancient Jar; for later Kagemusha of the Blue Flame, Yamatano Dragon Scroll, Haniwa.
* **Spells and Traps:** De-Spell, Dian Keto, Monster Reborn, Trap Hole, Waboku, Just Desserts, Reinforcements.
* **15 planned Convergence Monsters:** pictures only. **Ritual Reawakening cards:** not started. **The Ghoul:** report only.

## 2. What the new stats did

| Level | Average ATK before | Average ATK 0.12.0 | Change |
|---|---|---|---|
| 1 | 273 | 264 | -9 |
| 2 | 636 | 636 | +0 |
| 3 | 888 | 1280 | +392 |
| 4 | 1380 | 1561 | +181 |
| 5 | 1603 | 2136 | +534 |
| 6 | 2028 | 2356 | +328 |
| 7 | 2376 | 2458 | +81 |
| 8 | 2906 | 2804 | -102 |
| 9 | 3000 | 3000 | +0 |
| 11 | 3750 | 3750 | +0 |
| 12 | 4500 | 4500 | +0 |

**Search changes** (Sangan and the six recruiters)

* **Lost:** 25 monsters had 1500 ATK or less and now have more than 1700: Illusionist Faceless Mage, Hercules Beetle, Reaper of the Cards, Metal Guardian, Zanki, LaMoon, Gatekeeper, Megasonic Eye, Tatsunootoshigo, Saber Slasher, 30,000-Year White Turtle, Bolt Escargot and 13 more.
* **Gained:** 46 monsters above 1500 are now in reach. 168 of the 180 plain Level 4 monsters are now within the limit.
* **Witch of the Black Forest** (DEF 1500 or less): 54 monsters left her reach, 0 came in. Left: Swamp Battleguard, Battle Steer, Summoned Skull, Judge Man, Curse of Dragon, Garoozis, Kairyu-Shin, Dark Chimera, Crawling Dragon, Spirit of the Winds, Doma The Angel of Silence, Ancient Tool and 42 more.

**Weaker by comparison:** monsters whose own number did not change while their Level rose. Spear Dragon, Vorse Raider, Gemini Elf and Slate Warrior stay at 1900, but plain Level 4 monsters now have 1600 to 1800. Late opponents rely on exactly these cards.

## 3. Each opponent

"Gained" and "unchanged" look at the 0.12.0 deck, fillers included.

### 1. Tea Gardner (Level 1)

| Question | Answer |
|---|---|
| Stronger through new stats | Metal Guardian 1150 -> 2100, Shapesnatch 1200 -> 2100, Queen Bird 1200 -> 2100, Marie the Fallen One 1700 -> 2200, Stone D. 2000 -> 2400 |
| Weaker by comparison (own cards, ATK unchanged) | The Forgiving Maiden 850, Fire Princess 1300, St. Joan 2800 |
| Better effect in the deck | none |
| Lost a search | Metal Guardian, Queen Bird, Shapesnatch |
| Missing | Polymerization has St. Joan's materials, but nothing finds them |
| Conflicts with the theme | Random fillers |
| Changed Effect Monsters the proposal uses | Marie the Fallen One, Guardian of the Last Light, Shining Angel |

### 2. Tristan Taylor (Level 1)

| Question | Answer |
|---|---|
| Stronger through new stats | Illusionist Faceless Mage 1200 -> 2100, 30,000-Year White Turtle 1250 -> 2100, Sand Stone 1300 -> 2150, Spirit of the Mountain 1300 -> 2100, Tatsunootoshigo 1350 -> 2150, Bolt Escargot 1400 -> 2150, Stone D. 2000 -> 2400, Mikazukinoyaiba 2200 -> 2400 |
| Weaker by comparison (own cards, ATK unchanged) | Goblin Attack Force 2300 |
| Better effect in the deck | none |
| Lost a search | Illusionist Faceless Mage, Tatsunootoshigo, 30,000-Year White Turtle, Bolt Escargot, Sand Stone, Spirit of the Mountain |
| Missing | 33 fillers without a plan; Equip Cards without fitting Types |
| Conflicts with the theme | Random fillers, nine Level 5+ monsters among them |
| Changed Effect Monsters the proposal uses | Crimson Sentry |

### 3. Ryou Bakura (Level 1)

| Question | Answer |
|---|---|
| Stronger through new stats | Tatsunootoshigo 1350 -> 2150, Bolt Escargot 1400 -> 2150, Misairuzame 1400 -> 2150, Winged Egg of New Life 1400 -> 2150, Mikazukinoyaiba 2200 -> 2400, Maha Vailo 1550 -> 1600 |
| Weaker by comparison (own cards, ATK unchanged) | Slate Warrior 1900 |
| Better effect in the deck | none |
| Lost a search | Tatsunootoshigo, Bolt Escargot, Misairuzame, Winged Egg of New Life |
| Missing | No protection for Maha Vailo |
| Conflicts with the theme | Random fillers |
| Changed Effect Monsters the proposal uses | Maha Vailo, Reaper of the Cards, Abyssal Collector, Sangan |

### 4. Trusdale (Level 1)

| Question | Answer |
|---|---|
| Stronger through new stats | Steel Ogre Grotto #1 1400 -> 2150 |
| Weaker by comparison (own cards, ATK unchanged) | Mystic Tomato 1400, Witch of the Black Forest 1100, Sangan 1000, Exodia the Forbidden One 1000 |
| Better effect in the deck | Mystic Tomato, Sangan |
| Lost a search | Steel Ogre Grotto #1 |
| Missing | Walls to survive |
| Conflicts with the theme | Seven weak fillers |
| Changed Effect Monsters the proposal uses | Sangan, Mystic Tomato |

### 5. Yugi Muto (Level 1)

| Question | Answer |
|---|---|
| Stronger through new stats | Gatekeeper 1500 -> 2150, Megasonic Eye 1500 -> 2150, Mikazukinoyaiba 2200 -> 2400 |
| Weaker by comparison (own cards, ATK unchanged) | Witch of the Black Forest 1100, Gemini Elf 1900, Sangan 1000, Summoned Skull 2500 |
| Better effect in the deck | Sangan |
| Lost a search | Gatekeeper, Megasonic Eye |
| Missing | His own famous monsters |
| Conflicts with the theme | Royal Decree switches off his own seven Traps |
| Changed Effect Monsters the proposal uses | Sangan |

### 6. Rex Raptor (Level 2)

| Question | Answer |
|---|---|
| Stronger through new stats | Leo Wizard 1350 -> 2200, Saber Slasher 1450 -> 2200, Zanki 1500 -> 2200, Ocubeam 1550 -> 2200, Sword Arm of Dragon 1750 -> 2300, Megazowler 1800 -> 2300, Mad Sword Beast 1400 -> 1700, Mikazukinoyaiba 2200 -> 2400 and 4 more |
| Weaker by comparison (own cards, ATK unchanged) | none |
| Better effect in the deck | none |
| Lost a search | Zanki, Saber Slasher, Leo Wizard |
| Missing | Wasteland; more Dinosaurs |
| Conflicts with the theme | Twenty-four random fillers |
| Changed Effect Monsters the proposal uses | Mad Sword Beast, Giant Rat |

### 7. Espa Roba (Level 2)

| Question | Answer |
|---|---|
| Stronger through new stats | Lightning Conger 350 -> 1000, Ocubeam 1550 -> 2200, Rainbow Marine Mermaid 1550 -> 2200, Yamadron 1600 -> 2200, Togex 1600 -> 2200, Robolady 450 -> 1000, M-Warrior #2 500 -> 1000, Swordsman of Landstar 500 -> 1000 and 8 more |
| Weaker by comparison (own cards, ATK unchanged) | Jinzo 2400, Witch of the Black Forest 1100, Sangan 1000 |
| Better effect in the deck | Sangan |
| Lost a search | none |
| Missing | Machines for Jinzo |
| Conflicts with the theme | Jinzo switches off his own six Traps |
| Changed Effect Monsters the proposal uses | Sangan, Patrol Robo, Machine King, The Fiend Megacyber, Mystic Tomato |

### 8. Weevil Underwood (Level 2)

| Question | Answer |
|---|---|
| Stronger through new stats | Petit Angel 600 -> 1200, Metal Fish 1600 -> 2200, One-Eyed Shield Dragon 700 -> 1100, Armaill 700 -> 1100, Spiked Snail 700 -> 1100, Tenderness 700 -> 1100, Rock Ogre Grotto #2 700 -> 1100, Kumootoko 700 -> 1100 and 2 more |
| Weaker by comparison (own cards, ATK unchanged) | Witch of the Black Forest 1100, Sangan 1000, Jirai Gumo 2200 |
| Better effect in the deck | Sangan |
| Lost a search | none |
| Missing | Insects that Flying Kamakiri #1 can fetch |
| Conflicts with the theme | Jirai Gumo needs a coin toss to attack |
| Changed Effect Monsters the proposal uses | 4-Starred Ladybug of Doom, Flying Kamakiri #1, Sangan |

### 9. Bonz (Level 2)

| Question | Answer |
|---|---|
| Stronger through new stats | Machine Attacker 1600 -> 2250, Crawling Dragon 1600 -> 2250, The Drdek 700 -> 1300, Turtle Raccoon 700 -> 1300, Djinn the Watcher of the Wind 700 -> 1300, Graveyard and the Hand of Invitation 700 -> 1300, Wood Clown 800 -> 1200, Rock Ogre Grotto #1 800 -> 1200 and 2 more |
| Weaker by comparison (own cards, ATK unchanged) | Slate Warrior 1900, Witch of the Black Forest 1100, The Bistro Butcher 1800, La Jinn the Mystical Genie of the Lamp 1800, Summoned Skull 2500 |
| Better effect in the deck | none |
| Lost a search | none |
| Missing | Zombies |
| Conflicts with the theme | Almost all of it: he is a Zombie duelist without a Zombie plan; Skull Servant's group stays unused |
| Changed Effect Monsters the proposal uses | Bone Mouse, Clown Zombie, Lord of the Skull Servants, Dark Dust Spirit, Sangan |

### 10. Mako Tsunami (Level 2)

| Question | Answer |
|---|---|
| Stronger through new stats | Octoberser 1600 -> 2250, Hunter Spider 1600 -> 2250, The Furious Sea King 800 -> 1400, The Shadow Who Controls the Dark 800 -> 1400, Kurama 800 -> 1400, Science Soldier 800 -> 1400, Beaked Snake 800 -> 1400, Synchar 800 -> 1400 and 3 more |
| Weaker by comparison (own cards, ATK unchanged) | Amphibian Beast 2400, Flying Fish 800, Giant Red Seasnake 1800, 7 Colored Fish 1800 |
| Better effect in the deck | none |
| Lost a search | none |
| Missing | A way to fetch the right WATER monster |
| Conflicts with the theme | Twelve of 14 fillers are not WATER |
| Changed Effect Monsters the proposal uses | The Legendary Fisherman, Mother Grizzly |

### 11. Mai Valentine (Level 3)

| Question | Answer |
|---|---|
| Stronger through new stats | Prisman 800 -> 1450, Mystical Sheep #2 800 -> 1450, Fairywitch 800 -> 1450, Dark Chimera 1610 -> 2250, Succubus Knight 1650 -> 2250, Harpie's Pet Dragon 2000 -> 2400, Harpie Lady 1300 -> 1640, Harpie Lady Sisters 1950 -> 2250 and 4 more |
| Weaker by comparison (own cards, ATK unchanged) | Harpie's Brother 1800 |
| Better effect in the deck | none |
| Lost a search | none |
| Missing | A way to find Harpie Lady |
| Conflicts with the theme | Six fillers that are not WIND |
| Changed Effect Monsters the proposal uses | Harpie Lady Sisters, Harpie's Pet Dragon, Flying Kamakiri #1, Sangan |

### 12. Bandit Keith (Level 3)

| Question | Answer |
|---|---|
| Stronger through new stats | Vishwar Randi 900 -> 1500, Two-Mouth Darkruler 900 -> 1500, Twin Long Rods #1 900 -> 1500, Blue-Eyed Silver Zombie 900 -> 1500, Spirit of the Winds 1700 -> 2250, Ancient Tool 1700 -> 2250, Pendulum Machine 1750 -> 2300, Slot Machine 2000 -> 2400 and 3 more |
| Weaker by comparison (own cards, ATK unchanged) | Barrel Dragon 2600, Overdrive 1600, Oni Tank T-34 1400, Cyber-Tech Alligator 2500, Guardian of the Throne Room 1650, Zoa 2600 |
| Better effect in the deck | none |
| Lost a search | none |
| Missing | Field-wide boost for Machines |
| Conflicts with the theme | Three Gamble; one Slot Machine for three 7 Completed |
| Changed Effect Monsters the proposal uses | Machine King |

### 13. Joey Wheeler (Level 3)

| Question | Answer |
|---|---|
| Stronger through new stats | Alligator's Sword Dragon 1700 -> 2250, Baby Dragon 1200 -> 1600, Alligator's Sword 1500 -> 1660 |
| Weaker by comparison (own cards, ATK unchanged) | Zombyra the Dark 2100, Goblin Attack Force 2300, Jinzo 2400, Panther Warrior 2000, Spear Dragon 1900, Red-Eyes B. Dragon 2400, Axe Raider 1700, Summoned Skull 2500 |
| Better effect in the deck | none |
| Lost a search | none |
| Missing | Second Red-Eyes for B. Skull Dragon |
| Conflicts with the theme | Jinzo switches off his own Traps |
| Changed Effect Monsters the proposal uses | Crimson Avenger |

### 14. Maximillion Pegasus (Level 3)

| Question | Answer |
|---|---|
| Stronger through new stats | none |
| Weaker by comparison (own cards, ATK unchanged) | Cyber Jar 900, Summoned Skull 2500, Slate Warrior 1900, Vorse Raider 1900, Toon Summoned Skull 2500, Toon Mermaid 1400 |
| Better effect in the deck | none |
| Lost a search | none |
| Missing | Polymerization; a way to find the Ritual |
| Conflicts with the theme | Vorse Raider and Summoned Skull |
| Changed Effect Monsters the proposal uses | Toon Summoned Skull |

### 15. Arkana (Level 4)

| Question | Answer |
|---|---|
| Stronger through new stats | Giant Mech-Soldier 1750 -> 2300, Neck Hunter 1750 -> 2300, Aqua Snake 1050 -> 1550, Solitude 1050 -> 1550, Battle Steer 1800 -> 2300, Barrel Lily 1100 -> 1550, Little D 1100 -> 1550, Waterdragon Fairy 1100 -> 1550 and 2 more |
| Weaker by comparison (own cards, ATK unchanged) | Cannon Soldier 1400, Dark Magician 2500 |
| Better effect in the deck | none |
| Lost a search | none |
| Missing | Spellcasters beside Dark Magician |
| Conflicts with the theme | Ten fillers |
| Changed Effect Monsters the proposal uses | Mystic Tomato, Sangan |

### 16. Rare Hunter (Level 4)

| Question | Answer |
|---|---|
| Stronger through new stats | none |
| Weaker by comparison (own cards, ATK unchanged) | Mystic Tomato 1400, Witch of the Black Forest 1100, Sangan 1000, Exodia the Forbidden One 1000 |
| Better effect in the deck | Mystic Tomato, Sangan |
| Lost a search | none |
| Missing | Walls |
| Conflicts with the theme | None |
| Changed Effect Monsters the proposal uses | Sangan, Mystic Tomato |

### 17. Umbra & Lumis (Level 4)

| Question | Answer |
|---|---|
| Stronger through new stats | Invader from Another Dimension 950 -> 1610, Emperor of the Land and Sea 1800 -> 2300, Mech Bass 1800 -> 2300, Grand Tiki Elder 1500 -> 1670, Seiyaryu 2500 -> 2600 |
| Weaker by comparison (own cards, ATK unchanged) | Vorse Raider 1900, Slate Warrior 1900, Masked Sorcerer 900, Summoned Skull 2500 |
| Better effect in the deck | none |
| Lost a search | none |
| Missing | Second Ritual Spell |
| Conflicts with the theme | Vorse Raider; fillers |
| Changed Effect Monsters the proposal uses | Abyssal Collector |

### 18. Strings (Level 4)

| Question | Answer |
|---|---|
| Stronger through new stats | Key Mace #2 1050 -> 1620, Pendulum Machine 1750 -> 2300, Moon Envoy 1100 -> 1630, Fairy Dragon 1100 -> 1620, Krokodilus 1100 -> 1620, Sea Kamen 1100 -> 1620, The Statue of Easter Island 1100 -> 1620, Fiend Reflection #2 1100 -> 1620 and 5 more |
| Weaker by comparison (own cards, ATK unchanged) | Vorse Raider 1900, Slate Warrior 1900, Spear Dragon 1900, Humanoid Slime 800, Summoned Skull 2500 |
| Better effect in the deck | none |
| Lost a search | none |
| Missing | Polymerization, Revival Jam and Worm Drake |
| Conflicts with the theme | Humanoid Slime without its Fusion partner |
| Changed Effect Monsters the proposal uses | Sangan |

### 19. Odion (Level 4)

| Question | Answer |
|---|---|
| Stronger through new stats | none |
| Weaker by comparison (own cards, ATK unchanged) | Spear Dragon 1900, Slate Warrior 1900, Cyber Jar 900, Summoned Skull 2500 |
| Better effect in the deck | none |
| Lost a search | none |
| Missing | Traps that always work |
| Conflicts with the theme | White Hole, Anti Raigeki, Call of the Grave, Call of the Dark, Gryphon Wing: each waits for one card |
| Changed Effect Monsters the proposal uses | none |

### 20. Ishizu Ishtar (Level 5)

| Question | Answer |
|---|---|
| Stronger through new stats | Gyakutenno Megami 1800 -> 2300, Marie the Fallen One 1700 -> 2200, Lesser Dragon 1200 -> 1640, Winged Dragon, Guardian of the Fortress #2 1200 -> 1640, Stone Ghost 1200 -> 1640 |
| Weaker by comparison (own cards, ATK unchanged) | Cure Mermaid 1500, Fire Princess 1300, Dunames Dark Witch 1800, Dark Elf 2000, St. Joan 2800 |
| Better effect in the deck | none |
| Lost a search | none |
| Missing | Polymerization and The Forgiving Maiden for St. Joan |
| Conflicts with the theme | Dark Elf costs 1000 Life Points per attack; St. Joan cannot be summoned |
| Changed Effect Monsters the proposal uses | Marie the Fallen One, Guardian of the Last Light, Shining Angel |

### 21. Marik Ishtar (Level 5)

| Question | Answer |
|---|---|
| Stronger through new stats | White Magical Hat 1000 -> 1200 |
| Weaker by comparison (own cards, ATK unchanged) | Slate Warrior 1900, Morphing Jar #2 800, Cyber Jar 900, The Bistro Butcher 1800, Vorse Raider 1900, Summoned Skull 2500 |
| Better effect in the deck | none |
| Lost a search | none |
| Missing | A better discarding monster |
| Conflicts with the theme | Name of a card that does not exist (0x12D1) |
| Changed Effect Monsters the proposal uses | Abyssal Collector |

### 22. Seto Kaiba (Level 5)

| Question | Answer |
|---|---|
| Stronger through new stats | none |
| Weaker by comparison (own cards, ATK unchanged) | Goblin Attack Force 2300, Slate Warrior 1900, Vorse Raider 1900, Cyber-Tech Alligator 2500, Barrel Dragon 2600, Spear Dragon 1900 |
| Better effect in the deck | none |
| Lost a search | none |
| Missing | Second Polymerization; Pot of Greed |
| Conflicts with the theme | 38 of 44 cards are the same as in the Duel Computer's deck: little identity |
| Changed Effect Monsters the proposal uses | none |

### 23. Shadi (Level 5)

| Question | Answer |
|---|---|
| Stronger through new stats | Parrot Dragon 2000 -> 2350, Disk Magician 1350 -> 1650, Behegon 1350 -> 1650, Ancient Lizard Warrior 1400 -> 1650 |
| Weaker by comparison (own cards, ATK unchanged) | Goblin Attack Force 2300, Vorse Raider 1900, Slate Warrior 1900 |
| Better effect in the deck | none |
| Lost a search | none |
| Missing | Any Egyptian card |
| Conflicts with the theme | Same missing card 0x12D1; Chain Energy hurts himself too |
| Changed Effect Monsters the proposal uses | Gravekeeper's Spear Soldier, Gravekeeper's Curse, Dark Dust Spirit, Sangan |

### 24. Simon (Level 6)

| Question | Answer |
|---|---|
| Stronger through new stats | none |
| Weaker by comparison (own cards, ATK unchanged) | Mystic Tomato 1400, Witch of the Black Forest 1100, Sangan 1000, Exodia the Forbidden One 1000, Slate Warrior 1900, Spear Dragon 1900 |
| Better effect in the deck | Mystic Tomato, Sangan |
| Lost a search | none |
| Missing | Walls |
| Conflicts with the theme | Spear Dragon ends in Defense Position with 0 DEF |
| Changed Effect Monsters the proposal uses | Sangan, Mystic Tomato, Guardian of the Last Light |

### 25. Yami Bakura (Level 6)

| Question | Answer |
|---|---|
| Stronger through new stats | none |
| Weaker by comparison (own cards, ATK unchanged) | Slate Warrior 1900, Witch of the Black Forest 1100, The Bistro Butcher 1800, La Jinn the Mystical Genie of the Lamp 1800, Summoned Skull 2500 |
| Better effect in the deck | none |
| Lost a search | none |
| Missing | Dark Necrofear |
| Conflicts with the theme | The Bistro Butcher lets you draw two cards; many Spells fight Destiny Board for the five Spell and Trap Zones |
| Changed Effect Monsters the proposal uses | Abyssal Collector, Sangan |

### 26. Yami Marik (Level 6)

| Question | Answer |
|---|---|
| Stronger through new stats | White Magical Hat 1000 -> 1200 |
| Weaker by comparison (own cards, ATK unchanged) | Morphing Jar #2 800, Cyber Jar 900 |
| Better effect in the deck | none |
| Lost a search | none |
| Missing | Real attackers |
| Conflicts with the theme | Average ATK of 739 |
| Changed Effect Monsters the proposal uses | Helpoemer |

### 27. Duel Computer (Level 6)

| Question | Answer |
|---|---|
| Stronger through new stats | none |
| Weaker by comparison (own cards, ATK unchanged) | Goblin Attack Force 2300, Slate Warrior 1900, Spear Dragon 1900, Vorse Raider 1900, Cyber-Tech Alligator 2500, Gemini Elf 1900 |
| Better effect in the deck | none |
| Lost a search | none |
| Missing | Pot of Greed, Graceful Charity |
| Conflicts with the theme | 38 of 44 cards are the same as in Kaiba's deck |
| Changed Effect Monsters the proposal uses | Machine King |

### 28. Yami Yugi (Level 6)

| Question | Answer |
|---|---|
| Stronger through new stats | Dark Magician Girl 2000 -> 2300 |
| Weaker by comparison (own cards, ATK unchanged) | Cyber Jar 900, Slate Warrior 1900, Gemini Elf 1900, Dark Magician 2500, Summoned Skull 2500 |
| Better effect in the deck | none |
| Lost a search | none |
| Missing | A way to find the Ritual |
| Conflicts with the theme | Three Dark Holes also destroy his own monsters |
| Changed Effect Monsters the proposal uses | Dark Magician Girl, Arcane Suppression, Sangan |

## 4. Difficulty

| Level | Duelists | Avg. ATK now | Avg. ATK proposed |
|---|---|---|---|
| 1 | Tea, Tristan, Ryou, Trusdale, Yugi | 1044 | 1282 |
| 2 | Rex, Espa, Weevil, Bonz, Mako | 1405 | 1542 |
| 3 | Mai, Bandit, Joey, Maximillion | 1788 | 1756 |
| 4 | Arkana, Rare Hunter, Umbra & Lumis, Strings, Odion | 1453 | 1370 |
| 5 | Ishizu, Marik Ishtar, Seto, Shadi | 1606 | 1606 |
| 6 | Simon, Yami Bakura, Yami Marik, Duel, Yami Yugi | 1516 | 1547 |

The table shows raw ATK only. Levels 4 to 6 also win by removal, Exodia, Destiny Board and Deck destruction, which ATK does not show. **Level 3 is above Level 4 in raw ATK**, today and in the proposal.

**The Ghouls.** Arkana, Rare Hunter, Umbra & Lumis, Strings and Odion form the campaign's Level 4 group. They keep their special treatment: illegal copies stay where they are part of the character. Marik and Yami Marik lead them, but play at Levels 5 and 6. The entry "Ghouls" (number 29) has no deck.

## 5. Compatibility checks

| Check | Result |
|---|---|
| 40-60 main cards | PASS, 28 of 28 (script) |
| Three copies at most | PASS, 28 of 28 (script) |
| Every card exists in 0.12.0 | PASS (script) |
| Fusion materials and Polymerization | PASS for all 10 decks with a Fusion Deck, against the ROM's recipe table |
| Ritual Monster with its Spell | PASS for Pegasus, Umbra & Lumis and Yami Yugi |
| Search targets | counted in each proposal |
| The game's list of limited cards | **NOT DECODED.** I found the size check but no table of limits |
| Decks built by the game | **NOT TESTED** |
| Duels against the proposed decks | **NOT TESTED** |

## 6. What the computer may not manage

* **Spells:** it only plays Spells named in two fixed lists (54 and 39 entries) or in special code. Any other Spell stays in its hand. The proposals follow this, with the two warnings below.
* **Elegant Egotist and 7 Completed** are owned by Mai and Keith, but I did not find them in those lists.
* **Dark Hole:** by its code, once it cannot win a battle, it may play Dark Hole although it owns more monsters than you. This was read, not yet tested.
* **Convergence Summons:** never.
* **Our cards:** effects that need a choice take the first legal card. The computer does not value the effects, only ATK and DEF.

| Duelist | FLIP effects | Needs a decision | Automatic or ours |
|---|---|---|---|
| Tea Gardner | Skelengel | Hysteric Fairy, Shining Angel | Dancing Fairy, Hoshiningen, Guardian of the Last Light |
| Tristan Taylor | - | Crimson Sentry | Hayabusa Knight |
| Ryou Bakura | Reaper of the Cards | - | Witch's Apprentice, Abyssal Collector |
| Trusdale | Skelengel | - | - |
| Yugi Muto | - | - | Kuriboh, Big Shield Gardna |
| Rex Raptor | - | Giant Rat | Gilasaurus |
| Espa Roba | - | Patrol Robo, The Fiend Megacyber | Jinzo #7, Machine King |
| Weevil Underwood | Parasite Paracide | Flying Kamakiri #1 | Arsenal Bug |
| Bonz | - | Pyramid Turtle | Bone Mouse, Clown Zombie, Lord of the Skull Servants, Dark Dust Spirit, Royal Keeper |
| Mako Tsunami | - | Mother Grizzly | Star Boy |
| Mai Valentine | - | Birdface, Flying Kamakiri #1 | - |
| Bandit Keith | - | - | Machine King |
| Joey Wheeler | - | - | Crimson Avenger |
| Maximillion Pegasus | - | Manga Ryu-Ran, Senju of the Thousand Hands, Sonic Bird | - |
| Arkana | - | Kycoo the Ghost Destroyer | - |
| Rare Hunter | Skelengel | - | - |
| Umbra & Lumis | - | - | Abyssal Collector |
| Strings | - | Revival Jam | - |
| Odion | - | Newdoria | - |
| Ishizu Ishtar | - | Airknight Parshath, Shining Angel | Guardian of the Last Light |
| Marik Ishtar | - | Don Zaloog | Abyssal Collector |
| Shadi | Gravekeeper's Guard | - | Gravekeeper's Spear Soldier, Gravekeeper's Curse, Royal Keeper, Guardian Sphinx, Dark Dust Spirit |
| Simon | Skelengel | - | Guardian of the Last Light |
| Yami Bakura | - | Newdoria | Dark Necrofear, Abyssal Collector |
| Yami Marik | - | Newdoria, Don Zaloog | Helpoemer, Dark Ruler Ha Des |
| Duel Computer | - | - | Machine King |
| Yami Yugi | - | Kycoo the Ghost Destroyer, Senju of the Thousand Hands | Buster Blader, Kuriboh, Arcane Suppression |

Only cards that no original opponent has in their own list are shown.

## 7. Decisions for you

1. **How hard should Level 1 be?** The proposals make it clearly stronger than today. I recommend testing them first and weakening Tristan and Tea if needed, whose average ATK rises most.
2. **Campaign or Championship only?** The campaign has its own lists and every change affects unlocking by wins. I recommend trying the decks in the Championship first; the campaign follows once they are tested.
3. **Pegasus:** this proposal is a Toon deck with Relinquished. The Thousand-Eyes Cult deck is a second deck for him, best kept to the Championship.
4. **Illegal copies:** may Arkana, Yami Bakura and Yami Yugi keep two or three copies of cards like Raigeki, as in the original?
