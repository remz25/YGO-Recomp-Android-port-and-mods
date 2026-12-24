# WCT2004: battle tests of the 28 campaign decks

## How it was tested

* **Real duels** in the patched game (campaign, Level and deck as in the game), run in an emulator on a computer. Nobody played by hand; a script plays the human side with key presses. All results below are read from the game's own win and loss records.
* **Three kinds of player.** *Normal*: a 40-card deck of Level 4 monsters with 1600-1900 ATK, Raigeki, Dark Hole, Pot of Greed, Harpie's Feather Duster and Heavy Storm; summons its strongest monster and attacks only where it wins. *Weak*: random monsters and random attacks. *Strong field*: on turn 3 it is given Blue-Eyes White Dragon, Summoned Skull and Dark Magician.
* The script sets no Traps, makes no Tribute, Fusion or Ritual Summons and reads no effects. **A real player is better.** The numbers compare decks with each other; they are not a forecast for you.
* **Situations**: a chosen hand and field, then one whole turn of the computer, for cards that rarely come up by chance.

## Results

| Group | Duels | Computer won | lost | draw | unfinished | stuck |
|---|---|---|---|---|---|---|
| A: 28 opponents x 5 | 140 | 91 | 49 | 0 | 0 | 0 |
| B: Kaiba, Duel Computer, Yami Yugi after the Heavy Storm change | 18 | 15 | 3 | 0 | 0 | 0 |
| C: first ten opponents in 0.12.0 (old decks and old computer), for comparison | 30 | 15 | 15 | 0 | 0 | 0 |
| D: Bakura, Pegasus, Arkana, Shadi, 5 more hands each | 20 | 8 | 12 | 0 | 0 | 0 |
| E: Pegasus in 0.12.0, 8 hands | 8 | 5 | 3 | 0 | 0 | 0 |

216 duels. No duel hung, none ended in a draw. Seven duels of group A reached the script's time limit and were played again to the end with the same starting numbers; the table holds the finished ones.
Group A was played before the computer learned Heavy Storm, groups B and D after it. Groups C and E are the complete 0.12.0: old decks **and** the old, simpler computer.

### Per opponent (group A)

W/L/D from the **computer's** side. "Rebuilt" = it lost all its monsters and later had one again.

| No. | Opponent | Level | Normal player, 3 hands | Weak player | Strong field against it | All | Average turns | Rebuilt | Strong monsters seen in these duels |
|---|---|---|---|---|---|---|---|---|---|
| 1 | Tea Gardner | 1 | 2/1/0 | 1/0/0 | 0/1/0 | 3/2/0 | 18 | 4 of 5 | St. Joan x1, Marie the Fallen One x2 |
| 2 | Tristan Taylor | 1 | 1/2/0 | 1/0/0 | 0/1/0 | 2/3/0 | 11 | 3 of 5 | Beautiful Beast Trainer x1 |
| 3 | Ryou Bakura | 1 | 2/1/0 | 1/0/0 | 0/1/0 | 3/2/0 | 12 | 2 of 5 | The Earl of Demise x1 |
| 4 | Trusdale | 1 | 2/1/0 | 1/0/0 | 0/1/0 | 3/2/0 | 23 | 4 of 5 | - |
| 5 | Yugi Muto | 1 | 2/1/0 | 0/1/0 | 1/0/0 | 3/2/0 | 27 | 5 of 5 | Summoned Skull x3, Dark Magician x1, Gaia The Fierce Knight x1, Curse of Dragon x2 |
| 6 | Rex Raptor | 2 | 3/0/0 | 0/1/0 | 0/1/0 | 3/2/0 | 9 | 3 of 5 | Sword Arm of Dragon x1 |
| 7 | Espa Roba | 2 | 3/0/0 | 1/0/0 | 0/1/0 | 4/1/0 | 13 | 4 of 5 | Jinzo x1, Machine King x1, The Fiend Megacyber x2, Spikebot x3, Clockwork Owl x2 |
| 8 | Weevil Underwood | 2 | 3/0/0 | 1/0/0 | 0/1/0 | 4/1/0 | 10 | 3 of 5 | Empress Mantis x2 |
| 9 | Bonz | 2 | 2/1/0 | 1/0/0 | 0/1/0 | 3/2/0 | 11 | 3 of 5 | Dark Dust Spirit x1 |
| 10 | Mako Tsunami | 2 | 3/0/0 | 1/0/0 | 1/0/0 | 5/0/0 | 17 | 4 of 5 | Sea King Dragon x2, Amphibian Beast x1, Kairyu-Shin x3, The Legendary Fisherman x3 |
| 11 | Mai Valentine | 3 | 2/1/0 | 1/0/0 | 0/1/0 | 3/2/0 | 10 | 4 of 5 | Harpie's Pet Dragon x1 |
| 12 | Bandit Keith | 3 | 2/1/0 | 1/0/0 | 0/1/0 | 3/2/0 | 12 | 4 of 5 | Zoa x1, Cyber-Tech Alligator x3, Launcher Spider x1, Slot Machine x2, Machine King x3, Pendulum Machine x2 |
| 13 | Joey Wheeler | 3 | 2/1/0 | 1/0/0 | 0/1/0 | 3/2/0 | 9 | 3 of 5 | B. Skull Dragon x1, Summoned Skull x4, Thousand Dragon x1 |
| 14 | Maximillion Pegasus | 3 | 0/3/0 | 0/1/0 | 0/1/0 | 0/5/0 | 15 | 4 of 5 | Toon Summoned Skull x1, Relinquished x2 |
| 15 | Arkana | 4 | 1/2/0 | 1/0/0 | 0/1/0 | 2/3/0 | 9 | 4 of 5 | - |
| 16 | Rare Hunter | 4 | 2/1/0 | 0/1/0 | 1/0/0 | 3/2/0 | 16 | 5 of 5 | - |
| 17 | Umbra & Lumis | 4 | 3/0/0 | 1/0/0 | 0/1/0 | 4/1/0 | 9 | 2 of 5 | The Masked Beast x1, Summoned Skull x2 |
| 18 | Strings | 4 | 3/0/0 | 1/0/0 | 0/1/0 | 4/1/0 | 12 | 2 of 5 | Summoned Skull x4, Humanoid Worm Drake x1 |
| 19 | Odion | 4 | 1/2/0 | 1/0/0 | 0/1/0 | 2/3/0 | 24 | 5 of 5 | Summoned Skull x3 |
| 20 | Ishizu Ishtar | 5 | 2/1/0 | 1/0/0 | 0/1/0 | 3/2/0 | 31 | 3 of 5 | Marie the Fallen One x3, Airknight Parshath x3 |
| 21 | Marik Ishtar | 5 | 2/1/0 | 1/0/0 | 0/1/0 | 3/2/0 | 15 | 4 of 5 | Summoned Skull x2 |
| 22 | Seto Kaiba | 5 | 3/0/0 | 1/0/0 | 0/1/0 | 4/1/0 | 9 | 4 of 5 | Blue-Eyes White Dragon x1, Barrel Dragon x2, Cyber-Tech Alligator x2, Judge Man x1, Swordstalker x2, Luster Dragon x2 |
| 23 | Shadi | 5 | 1/2/0 | 1/0/0 | 1/0/0 | 3/2/0 | 11 | 3 of 5 | Dark Dust Spirit x1, Guardian Sphinx x3 |
| 24 | Simon | 6 | 1/2/0 | 1/0/0 | 1/0/0 | 3/2/0 | 23 | 4 of 5 | - |
| 25 | Yami Bakura | 6 | 3/0/0 | 1/0/0 | 0/1/0 | 4/1/0 | 11 | 5 of 5 | Summoned Skull x2, The Earl of Demise x1 |
| 26 | Yami Marik | 6 | 3/0/0 | 1/0/0 | 1/0/0 | 5/0/0 | 28 | 5 of 5 | Dark Ruler Ha Des x3, Helpoemer x4 |
| 27 | Duel Computer | 6 | 3/0/0 | 1/0/0 | 0/1/0 | 4/1/0 | 9 | 4 of 5 | Blue-Eyes White Dragon x3, Cyber-Tech Alligator x2, Machine King x1 |
| 28 | Yami Yugi | 6 | 3/0/0 | 1/0/0 | 1/0/0 | 5/0/0 | 14 | 4 of 5 | Magician of Black Chaos x1, Buster Blader x1, Summoned Skull x2, Dark Magician x2, Dark Magician Girl x3, Arcane Suppression x1 |

By Level, group A, normal player only:

| Level | Duels | Computer won | lost | Average turns |
|---|---|---|---|---|
| 1 | 15 | 9 | 6 | 22 |
| 2 | 15 | 14 | 1 | 15 |
| 3 | 12 | 6 | 6 | 13 |
| 4 | 15 | 10 | 5 | 15 |
| 5 | 12 | 8 | 4 | 21 |
| 6 | 15 | 13 | 2 | 17 |

### 0.12.0 and now, same player and same starting numbers

| Opponent | 0.12.0 W/L/D | Now W/L/D | Average turns 0.12.0 / now |
|---|---|---|---|
| 1 Tea Gardner | 1/2/0 | 2/1/0 | 23 / 24 |
| 2 Tristan Taylor | 1/2/0 | 1/2/0 | 15 / 13 |
| 3 Ryou Bakura | 2/1/0 | 2/1/0 | 23 / 18 |
| 4 Trusdale | 2/1/0 | 2/1/0 | 20 / 24 |
| 5 Yugi Muto | 0/3/0 | 2/1/0 | 15 / 32 |
| 6 Rex Raptor | 3/0/0 | 3/0/0 | 22 / 10 |
| 7 Espa Roba | 0/3/0 | 3/0/0 | 28 / 17 |
| 8 Weevil Underwood | 3/0/0 | 3/0/0 | 19 / 13 |
| 9 Bonz | 3/0/0 | 2/1/0 | 14 / 16 |
| 10 Mako Tsunami | 0/3/0 | 3/0/0 | 29 / 19 |

### Group B

| Opponent | Duels W/L/D | Average turns | Heavy Storm drawn / still in the hand at the end |
|---|---|---|---|
| Seto Kaiba | 5/1/0 | 10 | 3 / 3 |
| Duel Computer | 5/1/0 | 10 | 1 / 1 |
| Yami Yugi | 5/1/0 | 13 | 3 / 3 |

### Groups D and E: more hands for four opponents

Normal player, starting numbers 6-10, campaign decks as they are now. Pegasus also in 0.12.0 (old deck, old computer).

| Opponent | Group A (3 hands) | Group D (5 more hands) | Together |
|---|---|---|---|
| Ryou Bakura | 2/1/0 | 1/4/0 | 3/5/0 |
| Maximillion Pegasus | 0/3/0 | 2/3/0 | 2/6/0 |
| Arkana | 1/2/0 | 3/2/0 | 4/4/0 |
| Shadi | 1/2/0 | 2/3/0 | 3/5/0 |
| Pegasus in 0.12.0, the same 8 starting numbers | | | 5/3/0 |

## What this says about the difficulty

* The first ten opponents are stronger than in 0.12.0: 23 of 30 duels won instead of 15, against the same player and starting numbers. This is deck and improved computer together; the share of each was not measured.
* **Order of the Levels:** 1 (9 of 15), 2 (14 of 15), 3 (6 of 12), 4 (10 of 15), 5 (8 of 12), 6 (13 of 15). Level 6 is hard and Level 1 the easier start, but **Level 2 comes out too strong and Level 3 too weak.** With 12 to 15 duels a Level this is a tendency, not proof.
* **Pegasus is the weakest opponent:** 2 of 8 against the normal player, in 0.12.0 5 of 8, although the computer was simpler then. So his new deck probably plays worse. His Toons do nothing without Toon World.
* Bakura, Arkana and Shadi are about even with the normal player over eight hands.
* Mako, Yami Marik and Yami Yugi won all five duels of group A.

## Fusion, Ritual and boss monsters

"Performed" = the computer did it by itself with the cards in its hand, in a situation set up for it. "In a duel" = it also happened by chance in the duels above.

| Opponent | Summon | Performed | In a duel |
|---|---|---|---|
| Tea, Ishizu | St. Joan | PASS | yes (Tea) |
| Tristan | Karbonala Warrior | PASS | not seen |
| Yugi | Gaia the Dragon Champion | PASS | not seen |
| Rex | Bracchio-raidus | PASS | not seen |
| Joey | Thousand Dragon | PASS | yes |
| Joey | B. Skull Dragon | PASS | yes |
| Joey | Alligator's Sword Dragon | PASS | not seen |
| Pegasus | Thousand-Eyes Restrict | PASS | not seen |
| Strings | Humanoid Worm Drake | PASS | yes |
| Kaiba, Duel Computer | Blue-Eyes Ultimate Dragon | PASS | not seen |
| Pegasus | Relinquished (Ritual) | PASS | yes |
| Umbra & Lumis | The Masked Beast (Ritual) | PASS | yes |
| Yami Yugi | Magician of Black Chaos (Ritual) | PASS | yes |

## Cards the computer was seen using

* **All 8 Field Spells** of the lists: A Legendary Ocean, Umi, Yami, Forest, Wasteland, Rising Air Current, Luminous Spark, Sogen.
* **Equip Cards:** Sword of Deep-Seated, Horn of the Unicorn, Black Pendant, Axe of Despair, Laser Cannon Armor, Book of Secret Arts, Legendary Sword, Mage Power, United We Stand, Mask of Brutality, Machine Conversion Factory, Raise Body Heat; also Rush Recklessly and Limiter Removal.
* **Others:** Toon World and Toons, Change of Heart, Monster Reborn, Premature Burial, Delinquent Duo, Fusion Sage, Destiny Board, Heavy Storm, the Exodia win, the searchers and recruiters, Magician of Faith, Man-Eater Bug, the jars, Don Zaloog, Airknight Parshath, Crimson Avenger, Lord of the Skull Servants, Arcane Suppression.

## Failures and weaknesses of the computer

| Card | In the decks of | What happens | Already so in the original deck |
|---|---|---|---|
| Snatch Steal | 5, 6, 7, 12, 13, 14, 15 (x3), 21, 23, 26, 28 | **never played**, stays in the hand (22 of 27 duels in which it was drawn; otherwise discarded) | yes |
| Megamorph | 22, 27 | **never played** | yes |
| 7 Completed | 12 (x2) | **never played**. Teaching it would hang the duel: the game asks for ATK or DEF and the computer never answers | no |
| Cyber-Stein | 22, 27 (x2) | its effect is not used, only a 700 ATK monster | yes |
| Dark Necrofear | 25 | its own Special Summon is not used, so it is never played | no |
| Manga Ryu-Ran, Blue-Eyes Toon Dragon | 14 | seen on the field in only 1 of 10 duels each, and only with Toon World | no / yes |
| The Fiend Megacyber | 7 | came as a normal Tribute Summon; its free Special Summon was not seen | no |
| Revival Jam | 18 | played, its revival was not seen | no |
| Royal Keeper, Guardian Sphinx | 9, 23 | played, turning themselves face-down was not seen | no |

* Change of Heart was still in the hand at the end of 28 of 36 duels in which it was drawn, and Polymerization in 37 of 39: the computer waits for a good moment that often does not come.
* **Empty card after a Ritual:** if the computer offers monsters from its hand, one empty place stays in its hand until the end of the duel. The original game does exactly the same. It harms only the computer (one useless card).
* Heavy Storm was drawn in 7 duels of group B and never played there, because the script player hardly ever has Spells or Traps on the field. That the computer does play it was shown in situations: played with three cards against it, kept otherwise.

## NOT TESTED

* On a phone; the other four languages; the USA ROM.
* Against a player who sets Traps, uses effects or summons by Tribute, Fusion, Ritual or Convergence.
* Every single card of every deck in the computer's hands. Cards that do not appear above were not checked one by one.
* The unlock order over a whole campaign. The routine for it was not changed.
