# Level 1-2 Monster Effect Database

**Status: the Skull Servant group is in the game since 0.12.0 (see [new-effects.md](../new-effects.md)). The rest is a proposal.** Lists and existing effects are read from the project's own ROM (European version). Effects in sections 4-6 are ideas, none of them is built.

## Summary

|  | Level 1 | Level 2 |
|---|---|---|
| Normal | 17 | 71 |
| Effect | 16 | 35 |
| Ritual / Fusion | 1 / 1 | 0 / 0 |
| Free to redesign (no effect, in no opponent deck, in no Fusion recipe, not named by another card) | 9 | 4 |
| New effects proposed now | 9 | 4 |
| Possible later (used by early opponents) | 0 | 3 |

The proposal is built around **four groups of cards that work together**: Harpie, Skull Servant, Moth and Convergence. In each, one card searches, another brings a monster to the field and a third gets something back.

## 1. Design philosophy

* Low-Level monsters are chosen for what they do, not for ATK.
* A group shares a word in its card names and a goal. A single card of a group is weak; two or three together do something.
* Level 1: small, exact help (one named card). Level 2: starts a combo or helps several cards.
* Every strong step has a price: the turn's Normal Summon, a discard, or the card itself.
* Most low monsters stay as they are. Early opponents' decks are full of them.

## 2. Verified lists

`Packs`: R = the pack's rare tier.

### Level 1: Normal Monsters (17)

None of them has an effect.

| No. | ID | Name | Attr. | Type | ATK/DEF | Fusion material for | Opponents using it | Packs | Proposal |
|---|---|---|---|---|---|---|---|---|---|
| 9 | 0FAF | Shadow Specter | DARK | Zombie | 500/200 | - | Tea | 14 | - |
| 17 | 0FB7 | Right Leg of the Forbidden One | DARK | Spellcaster | 200/300 | - | Rare Hunter, Simon, Trusdale | 2R, 16R | - |
| 18 | 0FB8 | Left Leg of the Forbidden One | DARK | Spellcaster | 200/300 | - | Rare Hunter, Simon, Trusdale | 2R, 16R | - |
| 19 | 0FB9 | Right Arm of the Forbidden One | DARK | Spellcaster | 200/300 | - | Rare Hunter, Simon, Trusdale | 2R, 16R | - |
| 20 | 0FBA | Left Arm of the Forbidden One | DARK | Spellcaster | 200/300 | - | Rare Hunter, Simon, Trusdale | 2R, 16R | - |
| 24 | 0FBE | Skull Servant | DARK | Zombie | 300/200 | Zombie Warrior (recipe removed by our mod), Flame Ghost | - | 1, 16 | - |
| 121 | 1021 | Dark Plant | DARK | Plant | 300/400 | - | - | 14 | Lord of the Skull Servants |
| 164 | 104D | Ancient Jar | EARTH | Rock | 400/200 | - | - | 13 | new effect |
| 188 | 1066 | Key Mace | LIGHT | Fairy | 400/300 | - | - | 13 | Convergence Acolyte |
| 272 | 10BC | Petit Moth | EARTH | Insect | 300/200 | - | - | 3, 16 | - |
| 282 | 10C7 | Change Slime | WATER | Aqua | 400/300 | - | - | 13 | Prism Slime |
| 383 | 1131 | Dancing Elf | WIND | Fairy | 300/200 | - | - | 12 | Harpie Fledgling |
| 398 | 1141 | Bat | WIND | Machine | 300/350 | - | - | 12 | Harpie's Messenger |
| 484 | 1199 | Kattapillar | EARTH | Insect | 250/300 | - | - | 12 | new effect |
| 489 | 119E | Fungi of the Musk | DARK | Fiend | 400/300 | - | - | 12 | Silkspinner |
| 532 | 11CA | Bone Mouse | DARK | Zombie | 400/300 | - | - | 12 | new effect |
| 692 | 1283 | Thousand-Eyes Idol | DARK | Spellcaster | 0/0 | Thousand-Eyes Restrict | Pegasus | 9R, 17 | - |

### Level 1: Effect, Ritual and Fusion Monsters (18)

| No. | ID | Name | Kind | Attr. | Type | ATK/DEF | Role | Assessment | Effect in the ROM |
|---|---|---|---|---|---|---|---|---|---|
| 58 | 0FE0 | Kuriboh | Effect | DARK | Fiend | 300/200 | Defence | Good. Keep. | Discard this card from your hand to the Graveyard to make the damage inflicted to your Life Points by 1 opponent's monster 0. This effect must be activated during your opponent's Battle Phase. |
| 376 | 1129 | Mystic Lamp | Effect | DARK | Spellcaster | 400/300 | Direct attack | Weak: 400 damage. Same effect as five others. | This monster may attack your opponent's Life Points directly. |
| 381 | 112F | Zone Eater | Effect | WATER | Aqua | 250/200 | Slow removal | Weak: five turns. | A monster attacked by this card will be destroyed at the End Phase of the fifth turn after the attack. |
| 382 | 1130 | Steel Scorpion | Effect | EARTH | Machine | 250/300 | Slow removal | Weak and hard to use. | A non Machine-Type Monster attacking "Steel Scorpion" will be destroyed at the End Phase of your opponent's 2nd turn after the attack. |
| 385 | 1133 | Leghul | Effect | EARTH | Insect | 300/350 | Direct attack | Weak, repeated. | This monster may attack your opponent's Life Points directly. |
| 386 | 1134 | Ooguchi | Effect | WATER | Aqua | 300/250 | Direct attack | Weak, repeated. | This monster may attack your opponent's Life Points directly. |
| 387 | 1135 | Swordsman from a Foreign Land | Effect | EARTH | Warrior | 250/250 | Slow removal | Weak: same as Zone Eater. | A monster attacked by this card will be destroyed at the End Phase of the fifth turn after the attack. |
| 390 | 1138 | Monster Eye | Effect | DARK | Fiend | 250/350 | Recovery | Good idea, high price. Could cost 500. | At the cost of 1000 Life Points, you can return "Polymerization" from the Graveyard to your hand. |
| 415 | 1152 | Magician of Faith | Effect | LIGHT | Spellcaster | 300/400 | Recovery | Strong. Keep. | FLIP: Select 1 Spell Card from your Graveyard and return it to your hand. |
| 455 | 117B | Armed Ninja | Effect | EARTH | Warrior | 300/300 | Removal | Useful. Keep. | FLIP: Destroys 1 Spell Card on the field. If this card's target is face-down, flip it face-up. If the card is a Spell Card, it is destroyed. If not, it is returned to its face-down position. The flipped card is not activated. |
| 461 | 1181 | Sinister Serpent | Effect | WATER | Reptile | 300/250 | Recovery | Very strong as free cost. Keep; watch with every effect that says "discard". | During your Standby Phase, if a "Sinister Serpent" exists in your Graveyard, you can return the "Sinister Serpent" to your hand. |
| 470 | 118A | Ameba | Effect | WATER | Aqua | 300/350 | Control change | Niche. Keep. | When this card is face-up on the field and control shifts to your opponent, inflict 2000 points of Direct Damage to your opponent's Life Points. This effect can only be used once as long as this card remains face-up on the field. |
| 511 | 11B5 | Milus Radiant | Effect | EARTH | Beast | 300/250 | Attribute support | Useful. Keep. | As long as this card remains face-up on the field, increase the ATK of all EARTH monsters by 500 points and decrease the ATK of all WIND monsters by 400 points. |
| 531 | 11C9 | Griggle | Effect | EARTH | Plant | 350/300 | Control change | Niche. Keep. | When this card is face-up on the field and control shifts to your opponent, you gain 3000 Life Points. This effect can only be used once as long as this card remains face-up on the field. |
| 619 | 1221 | Queen's Double | Effect | EARTH | Warrior | 350/300 | Direct attack | Weak, repeated. | This monster may attack your opponent's Life Points directly. |
| 690 | 1281 | Relinquished | Ritual | DARK | Spellcaster | 0/0 | Boss (Ritual) | Keep. | This monster can take on the ATK and DEF of 1 opponent's monster on the field (a face-down monster results in an ATK and DEF of 0). Treat the selected monster as an Equip Spell Card and use it to equip "Relinquished". You may use this effect only once per turn... |
| 693 | 1284 | Thousand-Eyes Restrict | Fusion | DARK | Spellcaster | 0/0 | Boss (Fusion) | Keep. | "Relinquished" + "Thousand-Eyes Idol" As long as this card remains face-up on the field, other monsters cannot change their positions or attack. This monster can take on the ATK and DEF of 1 opponent's monster on the field (a face-down monster results in an AT... |
| 773 | 130B | The Unhappy Maiden | Effect | LIGHT | Spellcaster | 0/100 | Defence | Useful. Keep. | When this card is sent to the Graveyard as a result of battle, the Battle Phase for that turn ends immediately. |

### Level 2: Normal Monsters (71)

None of them has an effect.

| No. | ID | Name | Attr. | Type | ATK/DEF | Fusion material for | Opponents using it | Packs | Proposal |
|---|---|---|---|---|---|---|---|---|---|
| 8 | 0FAE | Mushroom Man | EARTH | Plant | 800/600 | - | Weevil | 14 | - |
| 50 | 0FD8 | Basic Insect | EARTH | Insect | 500/700 | - | Tristan | 1, 16 | - |
| 75 | 0FF1 | Man-Eating Plant | EARTH | Plant | 800/600 | - | Roba, Weevil | 14 | - |
| 97 | 1008 | Clown Zombie | DARK | Zombie | 1350/0 | - | - | 14 | new effect |
| 99 | 100B | Wings of Wicked Flame | FIRE | Pyro | 700/600 | Mavelus (recipe removed by our mod) | Yugi | 14 | - |
| 102 | 100E | Curtain of the Dark Ones | DARK | Spellcaster | 600/500 | Kamionwizard | Bakura, Tristan | 14 | - |
| 103 | 100F | Tomozaurus | EARTH | Dinosaur | 500/400 | - | Tea | 14 | - |
| 105 | 1011 | Kageningen | DARK | Warrior | 800/600 | - | Roba, Weevil | 14 | - |
| 120 | 1020 | Yamatano Dragon Scroll | WIND | Dragon | 900/300 | - | Mako | 14 | new effect |
| 128 | 1028 | Weather Control | LIGHT | Fairy | 600/400 | - | Tristan | 14 | - |
| 132 | 102C | Mystical Capture Chain | LIGHT | Fairy | 700/700 | - | Rex | 14 | - |
| 133 | 102D | Fiend's Hand | DARK | Zombie | 600/600 | - | Bakura, Tristan | 14 | - |
| 135 | 102F | Mystery Hand | DARK | Fiend | 500/500 | - | Tea | 14 | - |
| 143 | 1037 | The Bewitching Phantom Thief | DARK | Spellcaster | 700/700 | - | - | 13 | Convergence Echo |
| 150 | 103E | The Melting Red Shadow | WATER | Aqua | 500/700 | - | Tristan | 13 | - |
| 152 | 1040 | Fire Reaper | DARK | Zombie | 700/500 | - | Yugi | 13 | - |
| 155 | 1043 | Firegrass | EARTH | Plant | 700/600 | Darkfire Dragon | Yugi | 1 | - |
| 156 | 1044 | Man Eater | EARTH | Plant | 800/600 | - | Roba | 2 | - |
| 157 | 1045 | Dig Beak | EARTH | Beast | 500/800 | - | Tristan | 13 | - |
| 170 | 1054 | Hurricail | WIND | Spellcaster | 900/200 | - | Mako | 13 | - |
| 172 | 1056 | Fire Eye | FIRE | Pyro | 800/600 | - | Roba | 13 | - |
| 175 | 1059 | Phantom Dewan | DARK | Spellcaster | 700/600 | - | Yugi | 13 | - |
| 178 | 105C | Masked Clown | DARK | Warrior | 500/700 | - | Tristan | 13 | - |
| 179 | 105D | Lucky Trinket | LIGHT | Spellcaster | 600/800 | - | Bakura, Trusdale | 13 | - |
| 181 | 105F | Eyearmor | EARTH | Warrior | 600/500 | - | Bakura, Tristan | 13 | - |
| 187 | 1065 | LaLa Li-oon | WIND | Thunder | 600/600 | - | Bakura, Tristan | 13 | - |
| 191 | 1069 | Doron | EARTH | Warrior | 900/500 | - | Mako | 13 | - |
| 193 | 106B | Mech Mole Zombie | DARK | Zombie | 500/400 | - | Tea | 13 | - |
| 194 | 106C | Happy Lover | LIGHT | Fairy | 800/500 | - | Roba | 13 | - |
| 196 | 106E | Petit Dragon | WIND | Dragon | 600/700 | Darkfire Dragon | Bakura, Tristan | 1 | - |
| 198 | 1070 | Air Marmot of Nefariousness | EARTH | Beast | 400/600 | - | Tea | 13 | - |
| 199 | 1071 | Phantom Ghost | DARK | Zombie | 600/800 | - | Bakura, Trusdale | 13 | - |
| 203 | 1075 | Droll Bird | WIND | Winged Beast | 600/500 | - | Bakura, Tristan | 13 | - |
| 205 | 1077 | Winged Cleaver | EARTH | Insect | 700/700 | - | Yugi | 13 | - |
| 206 | 1078 | Hinotama Soul | FIRE | Pyro | 600/500 | Charubin the Fire Knight (recipe removed by our mod) | Bakura, Tristan | 1 | - |
| 207 | 1079 | Kaminarikozou | WIND | Thunder | 700/600 | - | Yugi | 13 | - |
| 208 | 107A | Meotoko | EARTH | Beast | 700/600 | - | Yugi | 13 | - |
| 210 | 107C | Kagemusha of the Blue Flame | EARTH | Warrior | 800/400 | - | Roba | 1 | new effect |
| 218 | 1084 | Midnight Fiend | DARK | Fiend | 800/600 | - | Roba | 13 | - |
| 222 | 1089 | Hitodenchak | WATER | Aqua | 600/700 | - | Bakura, Tristan | 13 | - |
| 224 | 108B | Hourglass of Life | LIGHT | Fairy | 700/600 | - | Yugi | 13 | - |
| 227 | 108E | Madjinn Gunn | DARK | Fiend | 600/800 | - | Bakura | 13 | - |
| 232 | 1093 | Haniwa | EARTH | Rock | 500/500 | - | Tea | 13 | new effect |
| 233 | 1094 | Yashinoki | EARTH | Plant | 800/600 | - | Roba | 13 | - |
| 237 | 1098 | Candle of Fate | DARK | Fiend | 600/600 | - | Bakura, Tristan | 13 | - |
| 240 | 109B | Meda Bat | DARK | Fiend | 800/400 | - | Rex, Roba | 2 | - |
| 249 | 10A4 | Embryonic Beast | DARK | Fiend | 500/750 | - | Tristan | 13 | - |
| 255 | 10AB | Wicked Mirror | DARK | Fiend | 700/600 | - | Yugi | 13 | - |
| 262 | 10B2 | Sectarian of Secrets | DARK | Spellcaster | 700/500 | - | Yugi | 13 | - |
| 279 | 10C3 | Serpent Marauder | EARTH | Reptile | 700/600 | - | Yugi | 13 | - |
| 285 | 10CA | Psychic Kappa | WATER | Aqua | 400/1000 | - | Tea | 7 | - |
| 408 | 114B | Cyber Commander | DARK | Machine | 750/700 | - | Rex | 12 | - |
| 422 | 115A | White Dolphin | WATER | Fish | 500/400 | - | Tea | 12 | - |
| 430 | 1162 | Turu-Purun | WATER | Aqua | 450/500 | - | Tea | 12 | - |
| 438 | 116A | Zarigun | WATER | Aqua | 600/700 | - | Bakura, Tristan | 12 | - |
| 462 | 1182 | Ganigumo | EARTH | Insect | 600/800 | - | Bakura | 12 | - |
| 471 | 118B | Korogashi | EARTH | Insect | 550/400 | - | Tristan | 12 | - |
| 472 | 118C | Boo Koo | DARK | Spellcaster | 650/500 | - | - | 12 | Harpie Songstress |
| 494 | 11A4 | Laughing Flower | EARTH | Plant | 900/500 | - | Mako | 12 | - |
| 520 | 11BE | Mechaleon | WATER | Reptile | 800/600 | - | Roba | 12 | - |
| 521 | 11BF | Mega Thunderball | WIND | Thunder | 750/600 | Kaminari Attack | Rex | 3 | - |
| 528 | 11C6 | Dharma Cannon | DARK | Machine | 900/500 | - | Mako | 12 | - |
| 533 | 11CB | Frog the Jam | WATER | Aqua | 700/500 | - | - | 12 | Convergence Adept |
| 540 | 11D2 | The Wandering Doomed | DARK | Zombie | 800/600 | - | Roba | 12 | - |
| 542 | 11D4 | Pot the Trick | EARTH | Rock | 400/400 | - | Tea | 12 | - |
| 547 | 11D9 | Wretched Ghost of the Attic | DARK | Fiend | 550/400 | - | Tristan | 12 | - |
| 563 | 11E9 | Abyss Flower | EARTH | Plant | 750/400 | - | Rex | 11 | - |
| 573 | 11F3 | Tentacle Plant | WATER | Plant | 500/600 | - | Tea, Tristan | 11 | - |
| 628 | 122A | Flame Viper | EARTH | Pyro | 400/450 | Pragtical | Tea | 11 | - |
| 910 | 13B8 | Flame Dancer | FIRE | Pyro | 550/450 | - | Tristan | 11 | - |
| 968 | 141D | Souls of the Forgotten | DARK | Fiend | 900/200 | - | Mako | 9 | - |

### Level 2: Effect, Ritual and Fusion Monsters (35)

| No. | ID | Name | Kind | Attr. | Type | ATK/DEF | Role | Assessment | Effect in the ROM |
|---|---|---|---|---|---|---|---|---|---|
| 16 | 0FB6 | Time Wizard | Effect | LIGHT | Spellcaster | 500/400 | Removal | Keep. | Toss a coin and call Heads or Tails. If you call it right, your opponent's monsters on the field are destroyed. If you call it wrong, your own monsters on the field are destroyed and you lose Life Points equal to half the total ATK of the destroyed monsters. T... |
| 56 | 0FDE | Larvae Moth | Effect | EARTH | Insect | 500/400 | Moth line | Weak body for the effort; helped by the Moth group below. | This monster can only be Special Summoned by offering "Petit Moth" as a Tribute on the 2nd of your turns after "Petit Moth" has been equipped with "Cocoon of Evolution". |
| 100 | 100C | Mask of Darkness | Effect | DARK | Fiend | 900/400 | Recovery | Strong. Keep. | FLIP: Select 1 Trap Card from your Graveyard and return it to your hand. |
| 407 | 114A | Cyber-Stein | Effect | DARK | Machine | 700/500 | Special Summon | Strong. Keep. | At the cost of 5000 of your own Life Points, you can Special Summon 1 Fusion Monster from your Fusion Deck in face-up Attack Position. |
| 409 | 114C | Jinzo #7 | Effect | DARK | Machine | 500/400 | Direct attack | Weak, repeated. | This monster may attack your opponent's Life Points directly. |
| 474 | 118E | Rainbow Flower | Effect | EARTH | Plant | 400/500 | Direct attack | Weak, repeated. | This monster may attack your opponent's Life Points directly. |
| 476 | 1190 | Needle Ball | Effect | DARK | Fiend | 750/700 | Damage | Bad trade: could cost 1000. | FLIP: You can inflict 1000 points of Direct Damage to your opponent's Life Points at the cost of 2000 of your own Life Points. |
| 478 | 1192 | Hoshiningen | Effect | LIGHT | Fairy | 500/700 | Attribute support | Useful. Keep. | As long as this card remains face-up on the field, increase the ATK of all LIGHT monsters by 500 points and decrease the ATK of all DARK monsters by 400 points. |
| 486 | 119B | Man-Eater Bug | Effect | EARTH | Insect | 450/600 | Removal | Strong. Keep. | FLIP: Destroys 1 monster on the field (regardless of position). |
| 500 | 11AA | Muka Muka | Effect | EARTH | Rock | 600/300 | Grows | Useful. Keep. | Increase the ATK and DEF of this card by 300 points for every card in your hand. |
| 508 | 11B2 | Star Boy | Effect | WATER | Aqua | 550/500 | Attribute support | Useful. Keep. | As long as this card remains face-up on the field, increase the ATK of all WATER monsters by 500 points and decrease the ATK of all FIRE monsters by 400 points. |
| 524 | 11C2 | Skelengel | Effect | LIGHT | Fairy | 900/400 | Draw | Useful. Keep. | FLIP: You can draw 1 card from your deck. |
| 525 | 11C3 | Hane-Hane | Effect | EARTH | Beast | 450/500 | Return | Useful. Keep. | FLIP: Select 1 Monster Card on the field (regardless of position) and return it to its owner's hand. |
| 546 | 11D8 | Needle Worm | Effect | EARTH | Insect | 750/600 | Deck | Keep. | FLIP: Discard 5 cards from the top of your opponent's Deck to his/her Graveyard. |
| 575 | 11F5 | Morphing Jar | Effect | EARTH | Rock | 700/600 | Draw | Strong. Keep. | FLIP: Both you and your opponent discard all cards in your hands and draw 5 cards from your respective Decks. |
| 582 | 11FC | Little Chimera | Effect | FIRE | Beast | 600/550 | Attribute support | Useful. Keep. | As long as this card remains face-up on the field, increase the ATK of all FIRE monsters by 500 points and decrease the ATK of all WATER monsters by 400 points. |
| 586 | 1200 | Penguin Soldier | Effect | WATER | Aqua | 750/500 | Return | Strong. Keep. | FLIP: You can return up to 2 Monster Cards from the field to the owner's hand. |
| 593 | 1207 | Bladefly | Effect | WIND | Insect | 600/700 | Attribute support | Useful. Keep. | As long as this card remains face-up on the field, increase the ATK of all WIND monsters by 500 points and decrease the ATK of all EARTH monsters by 400 points. |
| 595 | 1209 | Hiro's Shadow Scout | Effect | DARK | Fiend | 650/500 | Hand | Risky, niche. Keep. | FLIP: Your opponent draws 3 cards. Both players check the cards and any Spell Cards among them must be immediately discarded to the Graveyard. |
| 612 | 121A | Witch's Apprentice | Effect | DARK | Spellcaster | 550/500 | Attribute support | Useful. Keep. | As long as this card remains face-up on the field, increase the ATK of all DARK monsters by 500 points and decrease the ATK of all LIGHT monsters by 400 points. |
| 691 | 1282 | Jigen Bakudan | Effect | FIRE | Pyro | 200/1000 | Damage | Niche. Keep. | FLIP: After this card is flipped, offer it as a Tribute during your Standby Phase to destroy all monsters on your side of the field and inflict Direct Damage equal to half of the total ATK of the destroyed cards (excluding this monster) to your opponent's Life... |
| 709 | 12A1 | Parasite Paracide | Effect | EARTH | Insect | 500/300 | Insect support | Fits the Insect group. Keep. | FLIP: Put this card face-up in your opponent's Deck and shuffle it. When your opponent draws this card, it is immediately Special Summoned on your opponent's side of the field face-up in Defense Position and inflicts 1000 points of Direct Damage to your oppone... |
| 712 | 12A7 | Drill Bug | Effect | EARTH | Insect | 1100/200 | Search | Only for Parasite Paracide. Fits the Insect group. | When this card inflicts damage to your opponent's Life Points, you may take 1 "Parasite Paracide" card from your Deck, shuffle the Deck, and place "Parasite Paracide" face-down on top of the Deck. |
| 714 | 12A9 | Bite Shoes | Effect | DARK | Fiend | 500/300 | Position | Weak. | FLIP: Change the Attack or Defense Position of 1 face-up monster on the field. The card must remain face-up. |
| 815 | 1339 | Giant Germ | Effect | DARK | Fiend | 1000/100 | Special Summon from the Deck | Strong. Keep. | When this card is sent to the Graveyard as a result of battle, inflict 500 points of Direct Damage to your opponent's Life Points. You can also take cards of the same name from your Deck and Special Summon them to the field in face-up Attack Position. The Deck... |
| 816 | 133A | Nimble Momonga | Effect | EARTH | Beast | 1000/100 | Special Summon from the Deck | Strong. Keep. | When this card is sent to the Graveyard as a result of battle, increase your Life Points by 1000 points. You can also take cards of the same name from your Deck and Special Summon them to the field in face-down Defense Position. The Deck is then shuffled. |
| 817 | 133B | Spear Cretin | Effect | DARK | Fiend | 500/500 | Recovery to the field | Useful. Keep. | FLIP: After this card is flipped, when it is sent to the Graveyard, both you and your opponent select 1 monster from your respective Graveyards and Special Summon it on the field in face-up Attack Position or face-down Defense Position (no Tribute is required ... |
| 866 | 1370 | Kiseitai | Effect | DARK | Fiend | 300/800 | Equip | Useful. Keep. | When your opponent's monster attacks this card in face-down Defense Position, the attacking monster is equipped with this card (damage calculations are canceled). Treat this card as an Equip Spell Card. During each of your opponent's Standby Phases, increase y... |
| 904 | 13AB | Jowls of Dark Demise | Effect | WATER | Fiend | 200/100 | Control change | Useful. Keep. | Flip: Take control of one monster on your opponent's side of the field until the end of the turn in which this card's effect is activated. When the controlled monster attacks, it may cause Direct Damage to your opponent's Life Points. |
| 957 | 1412 | Bombardment Beetle | Effect | WIND | Insect | 400/900 | Removal | Niche. Keep. | FLIP: Flip 1 face-down Defense Position Monster Card on your opponent's side of the field face-up. If the flipped card is an Effect Monster Card, immediately destroy it without activating its effect. If the card is not an Effect Monster Card, return it to its ... |
| 1062 | 14DD | Troop Dragon | Effect | WIND | Dragon | 700/800 | Special Summon from the Deck | Useful. Keep. | When this card is destroyed and sent to the Graveyard, you may select one "Troop Dragon" from your Deck and Special Summon it to the field in face-up Attack or Defense Position. The Deck should then be shuffled. |
| 1072 | 14FF | Yata-Garasu | Effect | WIND | Fiend | 200/100 | Lock | Too strong if anything. Keep out of searches. | This card cannot be Special Summoned. It can be Normal Summoned, Flip Summoned or flipped face-up, and will return to its owner's hand during the End Phase of the relevant turn. If this card causes Battle Damage to your opponent's Life Points, your opponent mu... |
| 1087 | 1524 | Sasuke Samurai | Effect | WIND | Warrior | 500/800 | Removal | Useful. Keep. | When this monster attacks a face-down monster in Defense Position, damage calculation is not carried out and the monster is destroyed immediately without being flipped face-up. |
| 1094 | 152D | 8-Claws Scorpion | Effect | DARK | Insect | 300/200 | Attack | Niche. Keep. | You can flip this card into face-down Defense Position once per turn during your Main Phase. When the 8-Claws Scorpion targets a face-down Defense Position monster in battle, the Scorpion's ATK becomes 2400 during the relevant damage calculation only. |
| 1124 | 1597 | Nightmare Horse | Effect | DARK | Zombie | 500/400 | Direct attack | Weak, repeated. | This monster can cause Direct Damage to your opponent's Life Points, even if there is a monster on your opponent's side of the field. |

## 3. What exists today

* **Search and draw:** only Skelengel, Morphing Jar and Drill Bug among these Levels.
* **Recovery:** Magician of Faith (Spell), Mask of Darkness (Trap), Monster Eye (Polymerization), Sinister Serpent (itself), Spear Cretin (monster).
* **Special Summon from the Deck:** Giant Germ, Nimble Momonga, Troop Dragon, only copies of themselves.
* **Attribute support:** six cards, one per Attribute, complete.
* **Repeated:** seven monsters only attack directly. Good places for later redesigns.
* **Missing:** anything that supports a named group, a Tribute Summon or a Convergence Summon. That is what the proposal adds.

## 4. How groups (archetypes) can work

The game has no archetypes. A card only checks exact cards, a Type, an Attribute or a Level. For a group our code would carry its own list of members. The player recognises the group by the shared word in the name and in the text. That is safe, because the check is by card and not by the letters in the name.

| Group | Searcher | Summoner | Recovery | Goal |
|---|---|---|---|---|
| Harpie (WIND) | Harpie Fledgling | Harpie Songstress | Harpie's Messenger | Harpie Lady Sisters through Elegant Egotist; Harpie's Pet Dragon, +300 for each Harpie Lady |
| Skull Servant (DARK Zombie) | Bone Mouse | Clown Zombie | the Graveyard itself | Lord of the Skull Servants |
| Moth (EARTH Insect) | Kattapillar | (Cocoon of Evolution) | Silkspinner | Great Moth, Perfectly Ultimate Great Moth |
| Convergence | Convergence Acolyte | Convergence Adept | Convergence Echo | the six Convergence Monsters, helped by Prism Slime |

Example turns:
* **Harpie:** turn 1 Fledgling finds Elegant Egotist. Turn 2 Songstress is Tributed for Harpie Lady, Egotist brings Harpie Lady Sisters (1950). Later a Messenger returns the Egotist.
* **Skull Servant:** Bone Mouse is destroyed and finds a Skull Servant. Clown Zombie puts it on the field as a Tribute or material. Each one lost makes the Lord stronger.
* **Convergence:** Adept (WATER) discards a card and brings Prism Slime (LIGHT) from the Deck. Adept and Prism Slime, counted as WATER, make Tidal Sovereign, which returns a WATER monster.

Exodia's five pieces are Level 1-3. No proposed card may find them: Convergence Acolyte must leave them out.

## 5. Proposed effects

### Level 1

#### Harpie Fledgling

| Field |  |
|---|---|
| Card ID | No. 383, ID 1131 |
| Change | Dancing Elf is replaced by **Harpie Fledgling** |
| Level | 1 |
| Attribute / Type | WIND / Winged Beast (now WIND / Fairy) |
| ATK/DEF | 300/200 |
| Effect | When this card is Normal Summoned: you can add 1 "Harpie Lady" or 1 "Elegant Egotist" from your Deck to your hand. Then shuffle your Deck. |
| Category | Search |
| Restrictions | Normal Summon only, which is once per turn. |
| Balance | It uses the turn's Normal Summon and leaves a 300 ATK monster in attack range. |
| Feasibility | 3 new custom routine. Trigger: our hook at 0x08070FB8. Deck to hand: Senju of the Thousand Hands does this. |
| Computer | Picks the first legal card |
| Packs / opponents | 12 / none |

#### Harpie's Messenger

| Field |  |
|---|---|
| Card ID | No. 398, ID 1141 |
| Change | Bat is replaced by **Harpie's Messenger** |
| Level | 1 |
| Attribute / Type | WIND / Winged Beast (now WIND / Machine) |
| ATK/DEF | 300/350 |
| Effect | When this card is destroyed and sent to the Graveyard: return 1 "Elegant Egotist" from your Graveyard to your hand. |
| Category | Recovery |
| Restrictions | One named Spell only. |
| Balance | Cannot fetch strong Spells such as Harpie's Feather Duster. |
| Feasibility | 3 new custom routine. Trigger: as Abyssal Collector (tested). Spell to the hand: as Magician of Faith. |
| Computer | Only one legal card, so no wrong choice |
| Packs / opponents | 12 / none |

#### Bone Mouse

| Field |  |
|---|---|
| Card ID | No. 532, ID 11CA |
| Change | **Bone Mouse** keeps its name and gets an effect |
| Level | 1 |
| Attribute / Type | DARK / Zombie |
| ATK/DEF | 400/300 |
| Effect | When this card is sent from the field to the Graveyard: add 1 "Skull Servant" from your Deck to your hand. Then shuffle your Deck. |
| Category | Search |
| Restrictions | One named card. |
| Balance | Finds a 300 ATK Normal Monster. Fair even without a limit. |
| Feasibility | 3 new custom routine. Trigger: as Abyssal Collector. Deck to hand: Sangan. |
| Computer | Works by itself |
| Packs / opponents | 12 / none |

#### Lord of the Skull Servants

| Field |  |
|---|---|
| Card ID | No. 121, ID 1021 |
| Change | Dark Plant is replaced by **Lord of the Skull Servants** |
| Level | 1 |
| Attribute / Type | DARK / Zombie (now DARK / Plant) |
| ATK/DEF | 0/0 (now 300/400) |
| Effect | This card gains 600 ATK for each "Skull Servant" and "Bone Mouse" in your Graveyard. |
| Category | Other: grows |
| Restrictions | ATK 0 without a full Graveyard. |
| Balance | Three of them make 1800, six make 3600. Needs work and is open to Graveyard removal. |
| Feasibility | 2 existing custom routine can be extended. The ATK hook of Attribute Resonance (tested), counting the Graveyard as Dark Magician Girl does. |
| Computer | No choice needed. Computer would play it too early |
| Packs / opponents | 14 / none |

#### Kattapillar

| Field |  |
|---|---|
| Card ID | No. 484, ID 1199 |
| Change | **Kattapillar** keeps its name and gets an effect |
| Level | 1 |
| Attribute / Type | EARTH / Insect |
| ATK/DEF | 250/300 |
| Effect | When this card is Normal Summoned: you can add 1 "Petit Moth" or 1 "Cocoon of Evolution" from your Deck to your hand. Then shuffle your Deck. |
| Category | Search |
| Restrictions | Normal Summon only. |
| Balance | Great Moth takes 4 of your turns. This only makes it possible to try. |
| Feasibility | 3 new custom routine. As Harpie Fledgling. |
| Computer | Picks the first legal card |
| Packs / opponents | 12 / none |

#### Silkspinner

| Field |  |
|---|---|
| Card ID | No. 489, ID 119E |
| Change | Fungi of the Musk is replaced by **Silkspinner** |
| Level | 1 |
| Attribute / Type | EARTH / Insect (now DARK / Fiend) |
| ATK/DEF | 400/300 |
| Effect | When this card is sent from the field to the Graveyard: return 1 "Petit Moth" or "Cocoon of Evolution" from your Graveyard to your hand. |
| Category | Recovery |
| Restrictions | Two named cards. |
| Balance | Repairs a broken Moth line; adds nothing by itself. |
| Feasibility | 2 existing custom routine can be extended. Trigger: as Abyssal Collector. Graveyard to hand with a filter: our Tidal Sovereign (tested). |
| Computer | Picks the first legal card |
| Packs / opponents | 12 / none |

#### Convergence Acolyte

| Field |  |
|---|---|
| Card ID | No. 188, ID 1066 |
| Change | Key Mace is replaced by **Convergence Acolyte** |
| Level | 1 |
| Attribute / Type | LIGHT / Fairy |
| ATK/DEF | 400/300 |
| Effect | When this card is Normal Summoned: you can discard 1 card; add 1 Level 2 or lower monster from your Deck to your hand. Then shuffle your Deck. |
| Category | Search |
| Restrictions | Normal Summon and a discard. |
| Balance | One card for one card. Sinister Serpent makes the discard free; still only once per turn. |
| Feasibility | 3 new custom routine. As Harpie Fledgling, plus a discard as a cost (exists on cards such as Magic Jammer). |
| Computer | Needs work: it must not discard its best card |
| Packs / opponents | 13 / none |

#### Prism Slime

| Field |  |
|---|---|
| Card ID | No. 282, ID 10C7 |
| Change | Change Slime is replaced by **Prism Slime** |
| Level | 1 |
| Attribute / Type | LIGHT / Aqua (now WATER / Aqua) |
| ATK/DEF | 400/300 |
| Effect | When you Convergence Summon, this card can be used as a monster of any one Attribute. |
| Category | Convergence support |
| Restrictions | One Attribute per summon. |
| Balance | Slow and weak alone. Makes mixed decks possible. |
| Feasibility | 2 existing custom routine can be extended. Our own Attribute check in convergence.s. |
| Computer | Not used: the computer never Convergence Summons |
| Packs / opponents | 13 / none |

#### Ancient Jar

| Field |  |
|---|---|
| Card ID | No. 164, ID 104D |
| Change | **Ancient Jar** keeps its name and gets an effect |
| Level | 1 |
| Attribute / Type | EARTH / Rock |
| ATK/DEF | 400/200 |
| Effect | When this card is destroyed by battle and sent to the Graveyard: draw 1 card. |
| Category | Draw |
| Restrictions | Battle only. |
| Balance | Replaces itself, as other cards of the time do. |
| Feasibility | 2 existing custom routine can be extended. Trigger: as Crimson Avenger (tested). Draw: 0x0802D22C, a game routine. |
| Computer | Works by itself |
| Packs / opponents | 13 / none |

### Level 2

#### Harpie Songstress

| Field |  |
|---|---|
| Card ID | No. 472, ID 118C |
| Change | Boo Koo is replaced by **Harpie Songstress** |
| Level | 2 |
| Attribute / Type | WIND / Winged Beast (now DARK / Spellcaster) |
| ATK/DEF | 700/500 (now 650/500) |
| Effect | When this card is Normal Summoned: you can Tribute it; if you do, Special Summon 1 "Harpie Lady" from your Deck. She cannot attack this turn. |
| Category | Special Summon |
| Restrictions | Costs itself. No attack this turn. |
| Balance | One card for one 1300 ATK monster. Its worth is in what follows (Elegant Egotist, Harpie's Pet Dragon). |
| Feasibility | 3 new custom routine. Deck to field: our Ancient Verdant Dragon does this, tested. "Cannot attack this turn" is new. |
| Computer | Would do it always; harmless |
| Packs / opponents | 12 / none |

#### Clown Zombie

| Field |  |
|---|---|
| Card ID | No. 97, ID 1008 |
| Change | **Clown Zombie** keeps its name and gets an effect |
| Level | 2 |
| Attribute / Type | DARK / Zombie |
| ATK/DEF | 1350/0 |
| Effect | When this card is Normal Summoned: you can Special Summon 1 "Skull Servant" from your hand or Graveyard in Defense Position. |
| Category | Special Summon |
| Restrictions | Normal Summon only. |
| Balance | Gives a Tribute or a DARK material, not damage. |
| Feasibility | 3 new custom routine. Trigger: our hook. Graveyard to field: Spear Cretin does this. Choosing between hand and Graveyard is new. |
| Computer | Would do it always; harmless |
| Packs / opponents | 14 / none |

#### Convergence Adept

| Field |  |
|---|---|
| Card ID | No. 533, ID 11CB |
| Change | Frog the Jam is replaced by **Convergence Adept** |
| Level | 2 |
| Attribute / Type | WATER / Aqua |
| ATK/DEF | 700/500 |
| Effect | When this card is Normal Summoned: you can discard 1 card; Special Summon 1 Level 2 or lower monster with a different Attribute from your Deck in Defense Position. Its effects do not activate this turn. |
| Category | Special Summon |
| Restrictions | Normal Summon and a discard. |
| Balance | Two cards bring two materials. Today's six Convergence Monsters all need two of one Attribute, so on the same turn it only works with Prism Slime, and only for Tidal Sovereign (2400). |
| Feasibility | 3 new custom routine. Deck to field: our Ancient Verdant Dragon. Holding back the effects of the new monster is new. |
| Computer | Needs work, as above |
| Packs / opponents | 12 / none |

#### Convergence Echo

| Field |  |
|---|---|
| Card ID | No. 143, ID 1037 |
| Change | The Bewitching Phantom Thief is replaced by **Convergence Echo** |
| Level | 2 |
| Attribute / Type | DARK / Spellcaster |
| ATK/DEF | 700/700 |
| Effect | If this card is Tributed for a Convergence Summon: return 1 Normal Spell Card from your Graveyard to your hand after the summon. You cannot activate that card this turn. |
| Category | Recovery |
| Restrictions | Convergence Summon is once per turn. Not usable this turn. |
| Balance | No loop inside one turn. **The strongest idea here:** it can bring back Raigeki or Pot of Greed. See question 4. |
| Feasibility | 4 more engine research. Spell to the hand: Magician of Faith. "Not this turn" for one card in the hand is unknown. |
| Computer | Not used |
| Packs / opponents | 13 / none |

### Later, only if you want early opponents to have them too (Level 2)

#### Kagemusha of the Blue Flame

| Field |  |
|---|---|
| Card ID | No. 210, ID 107C |
| Change | **Kagemusha of the Blue Flame** keeps its name and gets an effect |
| Level | 2 |
| Attribute / Type | EARTH / Warrior |
| ATK/DEF | 800/400 |
| Effect | When this card is Tributed for the Tribute Summon of a Warrior: return 1 Level 4 or lower Warrior from your Graveyard to your hand. |
| Category | Recovery |
| Restrictions | Tribute Summon only. |
| Balance | Softens the price of a Tribute. |
| Feasibility | 3 new custom routine. Tribute event: Abyssal Collector sees it (tested). Which monster is summoned is not known at that moment. |
| Computer | Roba would profit by chance |
| Packs / opponents | 1 / Roba |

#### Yamatano Dragon Scroll

| Field |  |
|---|---|
| Card ID | No. 120, ID 1020 |
| Change | **Yamatano Dragon Scroll** keeps its name and gets an effect |
| Level | 2 |
| Attribute / Type | WIND / Dragon |
| ATK/DEF | 900/300 |
| Effect | When this card is destroyed by battle: add 1 Level 5 or higher Dragon from your Deck to your hand. Then shuffle your Deck. |
| Category | Search |
| Restrictions | Battle only, high Levels only. |
| Balance | The Dragon still needs its Tributes. |
| Feasibility | 3 new custom routine. Trigger: as Crimson Avenger. Deck to hand: Sangan. |
| Computer | Mako has no such Dragon to find |
| Packs / opponents | 14 / Mako |

#### Haniwa

| Field |  |
|---|---|
| Card ID | No. 232, ID 1093 |
| Change | **Haniwa** keeps its name and gets an effect |
| Level | 2 |
| Attribute / Type | EARTH / Rock |
| ATK/DEF | 500/500 |
| Effect | While in face-up Defense Position, this card is not destroyed by battle once per turn. |
| Category | Defence |
| Restrictions | Once per turn. |
| Balance | Holds one attacker, not two. |
| Feasibility | 3 new custom routine. Spirit Reaper is never destroyed by battle; the once-per-turn mark works as in Abyssal Collector. |
| Computer | Tea would profit without any choice |
| Packs / opponents | 13 / Tea |

### Existing effects that could be improved

* **Monster Eye:** 500 Life Points instead of 1000.
* **Needle Ball:** pay 1000 instead of 2000 Life Points.
* One or two of the seven direct attackers could later become members of a group.

## 6. Restrictions, loops and rulings

* "When Normal Summoned" needs no counter: there is one Normal Summon per turn. A monster brought by Giant Rat, Mystic Tomato and similar cards does not trigger.
* No card brings back a card that brings it back. Convergence Echo returns a Spell only through a Convergence Summon, once per turn.
* All searches end with a shuffle. A searched card would be shown to the opponent, as with Senju of the Thousand Hands.
* Every monster here has 1500 ATK or less, so Sangan and the recruiters find them all.
* Yata-Garasu is Level 2. Convergence Adept must not bring it (it cannot be Special Summoned), and Convergence Acolyte should leave it out.

## 7. Technical feasibility

| Need | What the project has | State |
|---|---|---|
| Deck to hand | the game does it for Sangan, Senju, Sonic Bird | in the game; our own version not built |
| Deck to field | Ancient Verdant Dragon | ours, tested |
| Graveyard to hand | Tidal Sovereign, Abyssal Overlord; for Spells Magician of Faith | ours for monsters, tested |
| Trigger when summoned | our hook at 0x08070FB8, today only for Convergence Summons | ours; needs a list of cards and the kind of summon |
| Trigger when sent to the Graveyard | Abyssal Collector (from the field), Crimson Avenger (battle) | ours, tested |
| ATK that changes | Attribute Resonance | ours, tested |
| Once per turn, for each copy | six free bits in the monster zone | ours, tested |
| Once per turn, for the player | one free byte found, used by Convergence Summoning | more would need research |
| Save states | everything is kept in the game's own memory | tested for the existing cards |
| In-game save | stores cards by number: a replaced card stays in the trunk under its new name | known from the cards built so far |
| Room in the effect table | fixed length; 86 entries belong to cards that are not in this game and are named nowhere in the code | enough for all ideas; each entry has to be checked |
| Effects started from the menu (like Monster Eye) | not done by us yet | avoided in this proposal |

By class: class 1 already in the game: none; class 2 existing custom routine can be extended: Lord of the Skull Servants, Silkspinner, Prism Slime, Ancient Jar; class 3 new custom routine: Harpie Fledgling, Harpie Songstress, Harpie's Messenger, Bone Mouse, Clown Zombie, Kattapillar, Convergence Acolyte, Convergence Adept; class 4 more engine research: Convergence Echo.

## 8. The computer

* **Fact:** none of the 13 cards is in an opponent's deck, so the computer would not play them unless decks are changed.
* **Fact:** the computer's card decisions name many cards one by one in the code. New cards are unknown to it and are judged like any other monster.
* **Fact:** where one of our effects needs a choice and the computer owns the card, our code takes the first legal one. It never waits.
* **Assumption:** it would summon these monsters at bad moments, because they are weak.
* **Needs extra work:** choosing what to discard (Acolyte, Adept), and choosing the best card in a search.
* The computer never Convergence Summons, so that group is for the player only.

## 9. Recommended order

1. **Skull Servant group.** Small, fair, and it brings the first Deck-to-hand search.
2. **Harpie group.** Uses the same parts and existing strong cards.
3. **Ancient Jar, Kattapillar, Silkspinner.** Mostly the same code again.
4. **Prism Slime, then Acolyte and Adept.** After the Convergence Sovereigns have been played on a phone.
5. **Convergence Echo.** Last, after research and your ruling.

As before: one card at a time, each tested before the next.

## 10. Questions for you

1. Are these the four groups you want, or would you swap one (for example Gravekeeper, Toon or Magnet Warrior)?
2. Is it fine to rename 9 old cards (Dancing Elf, Boo Koo, Bat, Dark Plant, Fungi of the Musk, Key Mace, Frog the Jam, Change Slime, The Bewitching Phantom Thief), or should all keep their names?
3. Lord of the Skull Servants: 600 ATK for each card in the Graveyard, or less?
4. Convergence Echo: any Normal Spell but not in the same turn, or only named weaker Spells?
5. Convergence Adept with Prism Slime makes Tidal Sovereign out of one card and a discard. Is that fine? If not, Adept should not be able to bring Prism Slime.
6. Should opponents get some of these cards in their decks later?
7. Start with the Skull Servant group?
