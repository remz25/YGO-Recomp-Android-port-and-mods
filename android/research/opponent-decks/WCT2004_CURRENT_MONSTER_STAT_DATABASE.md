# WCT2004: current monster stat database

Read from the released 0.12.0 ROM image itself (your European ROM plus the released patch, SHA-1 `51fe2cc7…247e6b`), not from design documents. 828 monster records, 1138 card records in all.

* **Slot** is the place in the card table; **ID** is the number the game code uses. "Changed" compares with the unpatched ROM.
* **Used by** counts the decks as the ROM's own deck builder makes them in 0.12.0, fillers included.
* Kind: Normal, Effect, Fusion, Ritual. For our own cards with new code, "Effect" is added in the text column even where the game's record says Normal or Fusion.

| Level | Records | Average ATK | Average DEF | Changed |
|---|---|---|---|---|
| 1 | 35 | 264 | 243 | 2 |
| 2 | 106 | 636 | 533 | 1 |
| 3 | 192 | 1280 | 923 | 161 |
| 4 | 259 | 1561 | 1208 | 155 |
| 5 | 103 | 2136 | 2165 | 95 |
| 6 | 66 | 2356 | 2259 | 64 |
| 7 | 40 | 2458 | 2260 | 16 |
| 8 | 23 | 2804 | 2513 | 6 |
| 9 | 2 | 3000 | 2850 | 0 |
| 10 | 0 | - | - | 0 |
| 11 | 1 | 3750 | 3400 | 0 |
| 12 | 1 | 4500 | 3800 | 0 |

## Duplicate and alternate records

* **Dark Magician**: slots 35 (ID 0FC9, Lv7 2500/2100), 974 (ID 142D, Lv7 2500/2100)
* **Polymerization**: slots 736 (ID 12E5, Spell), 765 (ID 1303, Spell)
* Opponents: Arkana uses the second Dark Magician, Yami Yugi the first. All opponents use the first Polymerization.
* Records sharing an ID with another record: none.
* Level 10 has no card in this game.

## Level 1 (35)

| Slot | ID | Name | Attribute | Type | ATK | DEF | Kind | Changed | Used by | Effect text |
|---|---|---|---|---|---|---|---|---|---|---|
| 9 | 0FAF | Shadow Specter | DARK | Zombie | 500 | 200 | Normal | - | Tea x1 |  |
| 164 | 104D | Ancient Jar | EARTH | Rock | 400 | 200 | Normal | - | - |  |
| 532 | 11CA | Bone Mouse | DARK | Zombie | 400 | 300 | Effect | effect | - | When this card is sent from the field to the Graveyard: add 1 "Skull Servant" from your Deck to your hand. Then shuffle your Deck. |
| 282 | 10C7 | Change Slime | WATER | Aqua | 400 | 300 | Normal | - | - |  |
| 489 | 119E | Fungi of the Musk | DARK | Fiend | 400 | 300 | Normal | - | - |  |
| 188 | 1066 | Key Mace | LIGHT | Fairy | 400 | 300 | Normal | - | - |  |
| 376 | 1129 | Mystic Lamp | DARK | Spellcaster | 400 | 300 | Effect | - | - | This monster may attack your opponent's Life Points directly. |
| 531 | 11C9 | Griggle | EARTH | Plant | 350 | 300 | Effect | - | - | When this card is face-up on the field and control shifts to your opponent, you gain 3000 Life Points. This effect can only be used once as long as this card remains face-up on the field. |
| 619 | 1221 | Queen's Double | EARTH | Warrior | 350 | 300 | Effect | - | - | This monster may attack your opponent's Life Points directly. |
| 470 | 118A | Ameba | WATER | Aqua | 300 | 350 | Effect | - | - | When this card is face-up on the field and control shifts to your opponent, inflict 2000 points of Direct Damage to your opponent's Life Points. This effect can only be used once as long as this card remains face-up on the field. |
| 455 | 117B | Armed Ninja | EARTH | Warrior | 300 | 300 | Effect | - | - | FLIP: Destroys 1 Spell Card on the field. If this card's target is face-down, flip it face-up. If the card is a Spell Card, it is destroyed. If not, it is returned to its face-down position. The flipped card is not activated. |
| 398 | 1141 | Bat | WIND | Machine | 300 | 350 | Normal | - | - |  |
| 383 | 1131 | Dancing Elf | WIND | Fairy | 300 | 200 | Normal | - | - |  |
| 58 | 0FE0 | Kuriboh | DARK | Fiend | 300 | 200 | Effect | - | - | Discard this card from your hand to the Graveyard to make the damage inflicted to your Life Points by 1 opponent's monster 0. This effect must be activated during your opponent's Battle Phase. |
| 385 | 1133 | Leghul | EARTH | Insect | 300 | 350 | Effect | - | - | This monster may attack your opponent's Life Points directly. |
| 415 | 1152 | Magician of Faith | LIGHT | Spellcaster | 300 | 400 | Effect | - | Yugi x1, Bonz x2, Umbra & Lumis x2, Strings x2, Odion x1, Marik Ishtar x3, Seto x2, Yami Bakura x2, Yami Marik x2, Duel x2 | FLIP: Select 1 Spell Card from your Graveyard and return it to your hand. |
| 511 | 11B5 | Milus Radiant | EARTH | Beast | 300 | 250 | Effect | - | - | As long as this card remains face-up on the field, increase the ATK of all EARTH monsters by 500 points and decrease the ATK of all WIND monsters by 400 points. |
| 386 | 1134 | Ooguchi | WATER | Aqua | 300 | 250 | Effect | - | - | This monster may attack your opponent's Life Points directly. |
| 272 | 10BC | Petit Moth | EARTH | Insect | 300 | 200 | Normal | - | - |  |
| 461 | 1181 | Sinister Serpent | WATER | Reptile | 300 | 250 | Effect | - | Yugi x1, Maximillion x1 | During your Standby Phase, if a "Sinister Serpent" exists in your Graveyard, you can return the "Sinister Serpent" to your hand. |
| 24 | 0FBE | Skull Servant | DARK | Zombie | 300 | 200 | Normal | - | - |  |
| 484 | 1199 | Kattapillar | EARTH | Insect | 250 | 300 | Normal | - | - |  |
| 390 | 1138 | Monster Eye | DARK | Fiend | 250 | 350 | Effect | - | - | At the cost of 1000 Life Points, you can return "Polymerization" from the Graveyard to your hand. |
| 382 | 1130 | Steel Scorpion | EARTH | Machine | 250 | 300 | Effect | - | - | A non Machine-Type Monster attacking "Steel Scorpion" will be destroyed at the End Phase of your opponent's 2nd turn after the attack. |
| 387 | 1135 | Swordsman from a Foreign Land | EARTH | Warrior | 250 | 250 | Effect | - | - | A monster attacked by this card will be destroyed at the End Phase of the fifth turn after the attack. |
| 381 | 112F | Zone Eater | WATER | Aqua | 250 | 200 | Effect | - | - | A monster attacked by this card will be destroyed at the End Phase of the fifth turn after the attack. |
| 20 | 0FBA | Left Arm of the Forbidden One | DARK | Spellcaster | 200 | 300 | Normal | - | Trusdale x1, Rare Hunter x3, Simon x1 |  |
| 18 | 0FB8 | Left Leg of the Forbidden One | DARK | Spellcaster | 200 | 300 | Normal | - | Trusdale x1, Rare Hunter x3, Simon x1 |  |
| 19 | 0FB9 | Right Arm of the Forbidden One | DARK | Spellcaster | 200 | 300 | Normal | - | Trusdale x1, Rare Hunter x3, Simon x1 |  |
| 17 | 0FB7 | Right Leg of the Forbidden One | DARK | Spellcaster | 200 | 300 | Normal | - | Trusdale x1, Rare Hunter x3, Simon x1 |  |
| 121 | 1021 | Lord of the Skull Servants | DARK | Zombie | 0 | 0 | Effect | NEW CARD (slot of Dark Plant) | - | This card gains 600 ATK for each "Skull Servant" and "Bone Mouse" in your Graveyard. |
| 690 | 1281 | Relinquished | DARK | Spellcaster | 0 | 0 | Ritual | - | Maximillion x2 | This monster can take on the ATK and DEF of 1 opponent's monster on the field (a face-down monster results in an ATK and DEF of 0). Treat the selected monster as an Equip Spell Card and use it to equip "Relinquished". You may use this effect only once per turn and can equip "Relinquished" with only 1 monster at a time. When your opponent's monster attacks this monster with an ATK higher than "Relinquished", the equipped monster is destroyed instead of "Relinquished". Any Life Point damage you receive from the attacking monster when "Relinquished" is equipped is also inflicted on your opponent. |
| 773 | 130B | The Unhappy Maiden | LIGHT | Spellcaster | 0 | 100 | Effect | - | - | When this card is sent to the Graveyard as a result of battle, the Battle Phase for that turn ends immediately. |
| 692 | 1283 | Thousand-Eyes Idol | DARK | Spellcaster | 0 | 0 | Normal | - | Maximillion x1 |  |
| 693 | 1284 | Thousand-Eyes Restrict | DARK | Spellcaster | 0 | 0 | Fusion | - | Maximillion x1 | "Relinquished" + "Thousand-Eyes Idol" As long as this card remains face-up on the field, other monsters cannot change their positions or attack. This monster can take on the ATK and DEF of 1 opponent's monster on the field (a face-down monster results in an ATK and DEF of 0). Treat the selected monster as an Equip Spell Card and use it to equip "Thousand-Eyes Restrict". You may use this effect only once per turn and can equip "Thousand-Eyes Restrict" with only 1 monster at a time. |

## Level 2 (106)

| Slot | ID | Name | Attribute | Type | ATK | DEF | Kind | Changed | Used by | Effect text |
|---|---|---|---|---|---|---|---|---|---|---|
| 97 | 1008 | Clown Zombie | DARK | Zombie | 1350 | 0 | Effect | effect | Mako x1 | When this card is Normal Summoned: you can Special Summon 1 "Skull Servant" from your hand or Graveyard in face-up Defense Position. |
| 712 | 12A7 | Drill Bug | EARTH | Insect | 1100 | 200 | Effect | - | - | When this card inflicts damage to your opponent's Life Points, you may take 1 "Parasite Paracide" card from your Deck, shuffle the Deck, and place "Parasite Paracide" face-down on top of the Deck. |
| 815 | 1339 | Giant Germ | DARK | Fiend | 1000 | 100 | Effect | - | - | When this card is sent to the Graveyard as a result of battle, inflict 500 points of Direct Damage to your opponent's Life Points. You can also take cards of the same name from your Deck and Special Summon them to the field in face-up Attack Position. The Deck is then shuffled. |
| 816 | 133A | Nimble Momonga | EARTH | Beast | 1000 | 100 | Effect | - | Tea x3, Maximillion x3, Ishizu x3 | When this card is sent to the Graveyard as a result of battle, increase your Life Points by 1000 points. You can also take cards of the same name from your Deck and Special Summon them to the field in face-down Defense Position. The Deck is then shuffled. |
| 528 | 11C6 | Dharma Cannon | DARK | Machine | 900 | 500 | Normal | - | Rex x1, Espa x1 |  |
| 191 | 1069 | Doron | EARTH | Warrior | 900 | 500 | Normal | - | Espa x1 |  |
| 170 | 1054 | Hurricail | WIND | Spellcaster | 900 | 200 | Normal | - | Rex x1, Espa x1 |  |
| 494 | 11A4 | Laughing Flower | EARTH | Plant | 900 | 500 | Normal | - | Rex x1, Espa x1 |  |
| 100 | 100C | Mask of Darkness | DARK | Fiend | 900 | 400 | Effect | - | Umbra & Lumis x2, Odion x1, Yami Marik x2 | FLIP: Select 1 Trap Card from your Graveyard and return it to your hand. |
| 524 | 11C2 | Skelengel | LIGHT | Fairy | 900 | 400 | Effect | - | - | FLIP: You can draw 1 card from your deck. |
| 968 | 141D | Souls of the Forgotten | DARK | Fiend | 900 | 200 | Normal | - | Rex x1, Espa x1 |  |
| 120 | 1020 | Yamatano Dragon Scroll | WIND | Dragon | 900 | 300 | Normal | - | Rex x1, Espa x1 |  |
| 172 | 1056 | Fire Eye | FIRE | Pyro | 800 | 600 | Normal | - | Rex x1 |  |
| 194 | 106C | Happy Lover | LIGHT | Fairy | 800 | 500 | Normal | - | Yugi x1 |  |
| 210 | 107C | Kagemusha of the Blue Flame | EARTH | Warrior | 800 | 400 | Normal | - | Yugi x1 |  |
| 105 | 1011 | Kageningen | DARK | Warrior | 800 | 600 | Normal | - | Rex x1 |  |
| 156 | 1044 | Man Eater | EARTH | Plant | 800 | 600 | Normal | - | Rex x1 |  |
| 75 | 0FF1 | Man-Eating Plant | EARTH | Plant | 800 | 600 | Normal | - | Rex x1 |  |
| 520 | 11BE | Mechaleon | WATER | Reptile | 800 | 600 | Normal | - | Yugi x1 |  |
| 240 | 109B | Meda Bat | DARK | Fiend | 800 | 400 | Normal | - | Yugi x1 |  |
| 218 | 1084 | Midnight Fiend | DARK | Fiend | 800 | 600 | Normal | - | Rex x1 |  |
| 8 | 0FAE | Mushroom Man | EARTH | Plant | 800 | 600 | Normal | - | Rex x1 |  |
| 540 | 11D2 | The Wandering Doomed | DARK | Zombie | 800 | 600 | Normal | - | Yugi x1 |  |
| 233 | 1094 | Yashinoki | EARTH | Plant | 800 | 600 | Normal | - | - |  |
| 563 | 11E9 | Abyss Flower | EARTH | Plant | 750 | 400 | Normal | - | Yugi x1 |  |
| 408 | 114B | Cyber Commander | DARK | Machine | 750 | 700 | Normal | - | Yugi x1 |  |
| 521 | 11BF | Mega Thunderball | WIND | Thunder | 750 | 600 | Normal | - | Yugi x1 |  |
| 476 | 1190 | Needle Ball | DARK | Fiend | 750 | 700 | Effect | - | - | FLIP: You can inflict 1000 points of Direct Damage to your opponent's Life Points at the cost of 2000 of your own Life Points. |
| 546 | 11D8 | Needle Worm | EARTH | Insect | 750 | 600 | Effect | - | Weevil x3, Shadi x3 | FLIP: Discard 5 cards from the top of your opponent's Deck to his/her Graveyard. |
| 586 | 1200 | Penguin Soldier | WATER | Aqua | 750 | 500 | Effect | - | Trusdale x1, Yugi x1, Weevil x1, Mako x2, Rare Hunter x1, Simon x1 | FLIP: You can return up to 2 Monster Cards from the field to the owner's hand. |
| 407 | 114A | Cyber-Stein | DARK | Machine | 700 | 500 | Effect | - | Seto x1, Duel x2 | At the cost of 5000 of your own Life Points, you can Special Summon 1 Fusion Monster from your Fusion Deck in face-up Attack Position. |
| 152 | 1040 | Fire Reaper | DARK | Zombie | 700 | 500 | Normal | - | Trusdale x1 |  |
| 155 | 1043 | Firegrass | EARTH | Plant | 700 | 600 | Normal | - | - |  |
| 533 | 11CB | Frog the Jam | WATER | Aqua | 700 | 500 | Normal | - | Ryou x1, Trusdale x1 |  |
| 224 | 108B | Hourglass of Life | LIGHT | Fairy | 700 | 600 | Normal | - | Trusdale x1 |  |
| 207 | 1079 | Kaminarikozou | WIND | Thunder | 700 | 600 | Normal | - | - |  |
| 208 | 107A | Meotoko | EARTH | Beast | 700 | 600 | Normal | - | - |  |
| 575 | 11F5 | Morphing Jar | EARTH | Rock | 700 | 600 | Effect | - | Maximillion x1, Odion x1, Marik Ishtar x2, Yami Marik x3 | FLIP: Both you and your opponent discard all cards in your hands and draw 5 cards from your respective Decks. |
| 132 | 102C | Mystical Capture Chain | LIGHT | Fairy | 700 | 700 | Normal | - | Yugi x1 |  |
| 175 | 1059 | Phantom Dewan | DARK | Spellcaster | 700 | 600 | Normal | - | - |  |
| 262 | 10B2 | Sectarian of Secrets | DARK | Spellcaster | 700 | 500 | Normal | - | Ryou x1, Trusdale x1 |  |
| 279 | 10C3 | Serpent Marauder | EARTH | Reptile | 700 | 600 | Normal | - | Trusdale x1 |  |
| 143 | 1037 | The Bewitching Phantom Thief | DARK | Spellcaster | 700 | 700 | Normal | - | - |  |
| 1062 | 14DD | Troop Dragon | WIND | Dragon | 700 | 800 | Effect | - | - | When this card is destroyed and sent to the Graveyard, you may select one "Troop Dragon" from your Deck and Special Summon it to the field in face-up Attack or Defense Position. The Deck should then be shuffled. |
| 255 | 10AB | Wicked Mirror | DARK | Fiend | 700 | 600 | Normal | - | Trusdale x1 |  |
| 205 | 1077 | Winged Cleaver | EARTH | Insect | 700 | 700 | Normal | - | - |  |
| 99 | 100B | Wings of Wicked Flame | FIRE | Pyro | 700 | 600 | Normal | - | - |  |
| 472 | 118C | Boo Koo | DARK | Spellcaster | 650 | 500 | Normal | - | Ryou x1 |  |
| 595 | 1209 | Hiro's Shadow Scout | DARK | Fiend | 650 | 500 | Effect | - | - | FLIP: Your opponent draws 3 cards. Both players check the cards and any Spell Cards among them must be immediately discarded to the Graveyard. |
| 593 | 1207 | Bladefly | WIND | Insect | 600 | 700 | Effect | - | - | As long as this card remains face-up on the field, increase the ATK of all WIND monsters by 500 points and decrease the ATK of all EARTH monsters by 400 points. |
| 237 | 1098 | Candle of Fate | DARK | Fiend | 600 | 600 | Normal | - | Tristan x1, Ryou x1 |  |
| 102 | 100E | Curtain of the Dark Ones | DARK | Spellcaster | 600 | 500 | Normal | - | Tristan x1, Ryou x1 |  |
| 203 | 1075 | Droll Bird | WIND | Winged Beast | 600 | 500 | Normal | - | Tristan x1 |  |
| 181 | 105F | Eyearmor | EARTH | Warrior | 600 | 500 | Normal | - | Tristan x1 |  |
| 133 | 102D | Fiend's Hand | DARK | Zombie | 600 | 600 | Normal | - | Tristan x1, Ryou x1 |  |
| 462 | 1182 | Ganigumo | EARTH | Insect | 600 | 800 | Normal | - | Tristan x1, Ryou x1 |  |
| 206 | 1078 | Hinotama Soul | FIRE | Pyro | 600 | 500 | Normal | - | Tristan x1 |  |
| 222 | 1089 | Hitodenchak | WATER | Aqua | 600 | 700 | Normal | - | Tristan x1, Ryou x1 |  |
| 187 | 1065 | LaLa Li-oon | WIND | Thunder | 600 | 600 | Normal | - | Tristan x1, Ryou x1 |  |
| 582 | 11FC | Little Chimera | FIRE | Beast | 600 | 550 | Effect | - | - | As long as this card remains face-up on the field, increase the ATK of all FIRE monsters by 500 points and decrease the ATK of all WATER monsters by 400 points. |
| 179 | 105D | Lucky Trinket | LIGHT | Spellcaster | 600 | 800 | Normal | - | Ryou x1 |  |
| 227 | 108E | Madjinn Gunn | DARK | Fiend | 600 | 800 | Normal | - | Tristan x1, Ryou x1 |  |
| 500 | 11AA | Muka Muka | EARTH | Rock | 600 | 300 | Effect | - | Yami Marik x3 | Increase the ATK and DEF of this card by 300 points for every card in your hand. |
| 196 | 106E | Petit Dragon | WIND | Dragon | 600 | 700 | Normal | - | Tristan x1, Ryou x1 |  |
| 199 | 1071 | Phantom Ghost | DARK | Zombie | 600 | 800 | Normal | - | Tristan x1, Ryou x1 |  |
| 128 | 1028 | Weather Control | LIGHT | Fairy | 600 | 400 | Normal | - | Tristan x1 |  |
| 438 | 116A | Zarigun | WATER | Aqua | 600 | 700 | Normal | - | Tristan x1, Ryou x1 |  |
| 910 | 13B8 | Flame Dancer | FIRE | Pyro | 550 | 450 | Normal | - | Tristan x1 |  |
| 471 | 118B | Korogashi | EARTH | Insect | 550 | 400 | Normal | - | Tristan x1 |  |
| 508 | 11B2 | Star Boy | WATER | Aqua | 550 | 500 | Effect | - | - | As long as this card remains face-up on the field, increase the ATK of all WATER monsters by 500 points and decrease the ATK of all FIRE monsters by 400 points. |
| 612 | 121A | Witch's Apprentice | DARK | Spellcaster | 550 | 500 | Effect | - | - | As long as this card remains face-up on the field, increase the ATK of all DARK monsters by 500 points and decrease the ATK of all LIGHT monsters by 400 points. |
| 547 | 11D9 | Wretched Ghost of the Attic | DARK | Fiend | 550 | 400 | Normal | - | Tristan x1 |  |
| 50 | 0FD8 | Basic Insect | EARTH | Insect | 500 | 700 | Normal | - | Tristan x1 |  |
| 714 | 12A9 | Bite Shoes | DARK | Fiend | 500 | 300 | Effect | - | - | FLIP: Change the Attack or Defense Position of 1 face-up monster on the field. The card must remain face-up. |
| 157 | 1045 | Dig Beak | EARTH | Beast | 500 | 800 | Normal | - | Tristan x1 |  |
| 249 | 10A4 | Embryonic Beast | DARK | Fiend | 500 | 750 | Normal | - | Tristan x1 |  |
| 232 | 1093 | Haniwa | EARTH | Rock | 500 | 500 | Normal | - | Tea x1 |  |
| 478 | 1192 | Hoshiningen | LIGHT | Fairy | 500 | 700 | Effect | - | - | As long as this card remains face-up on the field, increase the ATK of all LIGHT monsters by 500 points and decrease the ATK of all DARK monsters by 400 points. |
| 409 | 114C | Jinzo #7 | DARK | Machine | 500 | 400 | Effect | - | - | This monster may attack your opponent's Life Points directly. |
| 56 | 0FDE | Larvae Moth | EARTH | Insect | 500 | 400 | Effect | - | - | This monster can only be Special Summoned by offering "Petit Moth" as a Tribute on the 2nd of your turns after "Petit Moth" has been equipped with "Cocoon of Evolution". |
| 178 | 105C | Masked Clown | DARK | Warrior | 500 | 700 | Normal | - | Tea x1 |  |
| 193 | 106B | Mech Mole Zombie | DARK | Zombie | 500 | 400 | Normal | - | Tea x1 |  |
| 135 | 102F | Mystery Hand | DARK | Fiend | 500 | 500 | Normal | - | Tea x1 |  |
| 1124 | 1597 | Nightmare Horse | DARK | Zombie | 500 | 400 | Effect | - | - | This monster can cause Direct Damage to your opponent's Life Points, even if there is a monster on your opponent's side of the field. |
| 709 | 12A1 | Parasite Paracide | EARTH | Insect | 500 | 300 | Effect | - | - | FLIP: Put this card face-up in your opponent's Deck and shuffle it. When your opponent draws this card, it is immediately Special Summoned on your opponent's side of the field face-up in Defense Position and inflicts 1000 points of Direct Damage to your opponent's Life Points. From this point, all face-up Monster Cards on your opponent's side of the field are treated as Insect-Type monsters as long as this card remains face-up on the field. |
| 1087 | 1524 | Sasuke Samurai | WIND | Warrior | 500 | 800 | Effect | - | - | When this monster attacks a face-down monster in Defense Position, damage calculation is not carried out and the monster is destroyed immediately without being flipped face-up. |
| 817 | 133B | Spear Cretin | DARK | Fiend | 500 | 500 | Effect | - | - | FLIP: After this card is flipped, when it is sent to the Graveyard, both you and your opponent select 1 monster from your respective Graveyards and Special Summon it on the field in face-up Attack Position or face-down Defense Position (no Tribute is required for monsters of Level 5 or more). |
| 573 | 11F3 | Tentacle Plant | WATER | Plant | 500 | 600 | Normal | - | Tea x1 |  |
| 150 | 103E | The Melting Red Shadow | WATER | Aqua | 500 | 700 | Normal | - | Tea x1, Tristan x1 |  |
| 16 | 0FB6 | Time Wizard | LIGHT | Spellcaster | 500 | 400 | Effect | - | Joey x3 | Toss a coin and call Heads or Tails. If you call it right, your opponent's monsters on the field are destroyed. If you call it wrong, your own monsters on the field are destroyed and you lose Life Points equal to half the total ATK of the destroyed monsters. This card can be used only during your own turn, once per turn. |
| 103 | 100F | Tomozaurus | EARTH | Dinosaur | 500 | 400 | Normal | - | Tea x1 |  |
| 422 | 115A | White Dolphin | WATER | Fish | 500 | 400 | Normal | - | Tea x1 |  |
| 525 | 11C3 | Hane-Hane | EARTH | Beast | 450 | 500 | Effect | - | - | FLIP: Select 1 Monster Card on the field (regardless of position) and return it to its owner's hand. |
| 486 | 119B | Man-Eater Bug | EARTH | Insect | 450 | 600 | Effect | - | Weevil x3, Odion x3, Marik Ishtar x3, Yami Marik x2 | FLIP: Destroys 1 monster on the field (regardless of position). |
| 430 | 1162 | Turu-Purun | WATER | Aqua | 450 | 500 | Normal | - | Tea x1 |  |
| 198 | 1070 | Air Marmot of Nefariousness | EARTH | Beast | 400 | 600 | Normal | - | Tea x1 |  |
| 957 | 1412 | Bombardment Beetle | WIND | Insect | 400 | 900 | Effect | - | - | FLIP: Flip 1 face-down Defense Position Monster Card on your opponent's side of the field face-up. If the flipped card is an Effect Monster Card, immediately destroy it without activating its effect. If the card is not an Effect Monster Card, return it to its original position. |
| 628 | 122A | Flame Viper | EARTH | Pyro | 400 | 450 | Normal | - | Tea x1 |  |
| 542 | 11D4 | Pot the Trick | EARTH | Rock | 400 | 400 | Normal | - | - |  |
| 285 | 10CA | Psychic Kappa | WATER | Aqua | 400 | 1000 | Normal | - | Tea x1 |  |
| 474 | 118E | Rainbow Flower | EARTH | Plant | 400 | 500 | Effect | - | - | This monster may attack your opponent's Life Points directly. |
| 1094 | 152D | 8-Claws Scorpion | DARK | Insect | 300 | 200 | Effect | - | - | You can flip this card into face-down Defense Position once per turn during your Main Phase. When the 8-Claws Scorpion targets a face-down Defense Position monster in battle, the Scorpion's ATK becomes 2400 during the relevant damage calculation only. |
| 866 | 1370 | Kiseitai | DARK | Fiend | 300 | 800 | Effect | - | Tea x3, Ishizu x3 | When your opponent's monster attacks this card in face-down Defense Position, the attacking monster is equipped with this card (damage calculations are canceled). Treat this card as an Equip Spell Card. During each of your opponent's Standby Phases, increase your Life Points by half of the ATK of the monster equipped with this card. |
| 691 | 1282 | Jigen Bakudan | FIRE | Pyro | 200 | 1000 | Effect | - | - | FLIP: After this card is flipped, offer it as a Tribute during your Standby Phase to destroy all monsters on your side of the field and inflict Direct Damage equal to half of the total ATK of the destroyed cards (excluding this monster) to your opponent's Life Points. |
| 904 | 13AB | Jowls of Dark Demise | WATER | Fiend | 200 | 100 | Effect | - | - | Flip: Take control of one monster on your opponent's side of the field until the end of the turn in which this card's effect is activated. When the controlled monster attacks, it may cause Direct Damage to your opponent's Life Points. |
| 1072 | 14FF | Yata-Garasu | WIND | Fiend | 200 | 100 | Effect | - | - | This card cannot be Special Summoned. It can be Normal Summoned, Flip Summoned or flipped face-up, and will return to its owner's hand during the End Phase of the relevant turn. If this card causes Battle Damage to your opponent's Life Points, your opponent must skip their next Draw Phase. |

## Level 3 (192)

| Slot | ID | Name | Attribute | Type | ATK | DEF | Kind | Changed | Used by | Effect text |
|---|---|---|---|---|---|---|---|---|---|---|
| 903 | 13A9 | Arsenal Bug | EARTH | Insect | 2000 | 2000 | Effect | - | - | If there are no other face-up Insect-Type monsters on your side of the field, both the ATK and DEF of this monster become 1000 points. |
| 96 | 1007 | Dragon Zombie | DARK | Zombie | 1700 | 0 | Normal | stats, was 1600/0 | - |  |
| 163 | 104B | The Judgement Hand | EARTH | Warrior | 1700 | 700 | Normal | stats, was 1400/700 | - |  |
| 551 | 11DD | Darkworld Thorns | EARTH | Plant | 1650 | 900 | Normal | stats, was 1200/900 | - |  |
| 630 | 122C | Gruesome Goo | WATER | Aqua | 1650 | 700 | Normal | stats, was 1300/700 | - |  |
| 436 | 1168 | Kappa Avenger | WATER | Aqua | 1650 | 900 | Normal | stats, was 1200/900 | - |  |
| 543 | 11D5 | Oscillo Hero | EARTH | Warrior | 1650 | 700 | Normal | stats, was 1250/700 | - |  |
| 292 | 10D1 | Sonic Maid | EARTH | Warrior | 1650 | 900 | Normal | stats, was 1200/900 | - |  |
| 343 | 1108 | Stuffed Animal | EARTH | Warrior | 1650 | 900 | Normal | stats, was 1200/900 | - |  |
| 963 | 1418 | The All-Seeing White Tiger | WIND | Beast | 1650 | 500 | Normal | stats, was 1300/500 | - |  |
| 554 | 11E0 | Trakadon | EARTH | Dinosaur | 1650 | 800 | Normal | stats, was 1300/800 | - |  |
| 550 | 11DC | Yormungarde | EARTH | Reptile | 1650 | 900 | Normal | stats, was 1200/900 | - |  |
| 4 | 0FAA | Baby Dragon | WIND | Dragon | 1600 | 700 | Normal | stats, was 1200/700 | Joey x1 |  |
| 989 | 1456 | Bio-Mage | LIGHT | Fairy | 1600 | 1000 | Normal | stats, was 1150/1000 | - |  |
| 166 | 104F | Dark King of the Abyss | DARK | Fiend | 1600 | 800 | Normal | stats, was 1200/800 | - |  |
| 136 | 1030 | Dragon Statue | EARTH | Warrior | 1600 | 900 | Normal | stats, was 1100/900 | - |  |
| 246 | 10A1 | Enchanting Mermaid | WATER | Fish | 1600 | 900 | Normal | stats, was 1200/900 | - |  |
| 560 | 11E6 | Giant Scorpion of the Tundra | EARTH | Insect | 1600 | 1000 | Normal | stats, was 1100/1000 | - |  |
| 108 | 1014 | Hero of the East | EARTH | Warrior | 1600 | 1000 | Normal | stats, was 1100/1000 | - |  |
| 417 | 1155 | Ice Water | WATER | Aqua | 1600 | 900 | Normal | stats, was 1150/900 | - |  |
| 59 | 0FE1 | Mammoth Graveyard | EARTH | Dinosaur | 1600 | 800 | Normal | stats, was 1200/800 | - |  |
| 537 | 11CF | Mushroom Man #2 | EARTH | Warrior | 1600 | 800 | Effect | stats, was 1250/800 | - | A player controlling this monster loses 300 Life Points during each of his/her Standby Phases when this card is face-up on the field. Control of this card is shifted to your opponent by paying 500 Life Points at your own End Phase. |
| 247 | 10A2 | Nekogal #1 | EARTH | Beast | 1600 | 900 | Normal | stats, was 1100/900 | - |  |
| 65 | 0FE7 | Silver Fang | EARTH | Beast | 1600 | 800 | Normal | stats, was 1200/800 | - |  |
| 278 | 10C2 | Tao the Chanter | EARTH | Spellcaster | 1600 | 900 | Normal | stats, was 1200/900 | - |  |
| 130 | 102A | The 13th Grave | DARK | Zombie | 1600 | 900 | Normal | stats, was 1200/900 | - |  |
| 23 | 0FBD | The Wicked Worm Beast | EARTH | Beast | 1600 | 700 | Effect | stats, was 1400/700 | - | This card is returned to your hand at the end of your turn. |
| 47 | 0FD5 | Torike | EARTH | Beast | 1600 | 600 | Normal | stats, was 1200/600 | - |  |
| 61 | 0FE3 | Wolf | EARTH | Beast | 1600 | 800 | Normal | stats, was 1200/800 | - |  |
| 432 | 1164 | Aqua Snake | WATER | Aqua | 1550 | 900 | Normal | stats, was 1050/900 | Arkana x1 |  |
| 475 | 118F | Barrel Lily | EARTH | Plant | 1550 | 600 | Normal | stats, was 1100/600 | Arkana x1 |  |
| 568 | 11EE | Binding Chain | LIGHT | Fairy | 1550 | 1100 | Normal | stats, was 1000/1100 | - |  |
| 447 | 1173 | Bolt Penguin | WATER | Thunder | 1550 | 800 | Normal | stats, was 1100/800 | - |  |
| 868 | 1372 | Dark Bat | WIND | Winged Beast | 1550 | 1000 | Normal | stats, was 1000/1000 | - |  |
| 177 | 105B | Dark Shade | WIND | Fiend | 1550 | 1000 | Normal | stats, was 1000/1000 | - |  |
| 277 | 10C1 | Holograh | EARTH | Machine | 1550 | 700 | Normal | stats, was 1100/700 | Arkana x1 |  |
| 273 | 10BD | King Fog | DARK | Fiend | 1550 | 900 | Normal | stats, was 1000/900 | - |  |
| 596 | 120A | Lady of Faith | LIGHT | Spellcaster | 1550 | 800 | Normal | stats, was 1100/800 | - |  |
| 557 | 11E3 | Little D | EARTH | Dinosaur | 1550 | 700 | Normal | stats, was 1100/700 | Arkana x1 |  |
| 1060 | 14D9 | Lizard Soldier | WIND | Dragon | 1550 | 800 | Normal | stats, was 1100/800 | - |  |
| 270 | 10BA | Ray & Temperature | LIGHT | Fairy | 1550 | 1000 | Normal | stats, was 1000/1000 | - |  |
| 215 | 1081 | Solitude | EARTH | Beast-Warrior | 1550 | 1000 | Normal | stats, was 1050/1000 | Arkana x1 |  |
| 116 | 101C | Supporter in the Shadows | EARTH | Warrior | 1550 | 1000 | Normal | stats, was 1000/1000 | - |  |
| 348 | 110D | Three-Legged Zombies | DARK | Zombie | 1550 | 800 | Normal | stats, was 1100/800 | - |  |
| 138 | 1032 | Toad Master | WATER | Aqua | 1550 | 1000 | Normal | stats, was 1000/1000 | - |  |
| 418 | 1156 | Waterdragon Fairy | WATER | Aqua | 1550 | 700 | Normal | stats, was 1100/700 | Arkana x1 |  |
| 264 | 10B4 | Wetha | WATER | Aqua | 1550 | 900 | Normal | stats, was 1000/900 | - |  |
| 624 | 1226 | Acid Crawler | EARTH | Insect | 1500 | 700 | Normal | stats, was 900/700 | - |  |
| 186 | 1064 | Akakieisu | DARK | Spellcaster | 1500 | 800 | Normal | stats, was 1000/800 | - |  |
| 463 | 1183 | Alinsection | EARTH | Insect | 1500 | 700 | Normal | stats, was 950/700 | - |  |
| 171 | 1055 | Ancient Brain | DARK | Fiend | 1500 | 700 | Normal | stats, was 1000/700 | - |  |
| 552 | 11DE | Anthrosaurus | EARTH | Dinosaur | 1500 | 850 | Normal | stats, was 1000/850 | - |  |
| 613 | 121B | Armored Rat | EARTH | Beast | 1500 | 1100 | Normal | stats, was 950/1100 | - |  |
| 137 | 1031 | Blue-Eyed Silver Zombie | DARK | Zombie | 1500 | 700 | Normal | stats, was 900/700 | Bandit x1 |  |
| 174 | 1058 | Claw Reacher | DARK | Fiend | 1500 | 800 | Normal | stats, was 1000/800 | - |  |
| 239 | 109A | Dissolverock | EARTH | Rock | 1500 | 1000 | Normal | stats, was 900/1000 | - |  |
| 151 | 103F | Dokuroizo the Grim Reaper | DARK | Zombie | 1500 | 1200 | Normal | stats, was 900/1200 | - |  |
| 969 | 141E | Dokuroyaiba | FIRE | Fiend | 1500 | 400 | Normal | stats, was 1000/400 | - |  |
| 201 | 1073 | Dorover | WATER | Aqua | 1500 | 800 | Normal | stats, was 900/800 | - |  |
| 553 | 11DF | Drooling Lizard | EARTH | Reptile | 1500 | 800 | Normal | stats, was 900/800 | - |  |
| 514 | 11B8 | Eldeen | LIGHT | Spellcaster | 1500 | 1000 | Normal | stats, was 950/1000 | - |  |
| 140 | 1034 | Flame Manipulator | FIRE | Spellcaster | 1500 | 1000 | Normal | stats, was 900/1000 | - |  |
| 589 | 1203 | Liquid Beast | WATER | Aqua | 1500 | 800 | Normal | stats, was 950/800 | - |  |
| 572 | 11F2 | Living Vase | EARTH | Plant | 1500 | 1100 | Normal | stats, was 900/1100 | - |  |
| 158 | 1046 | M-Warrior #1 | EARTH | Warrior | 1500 | 500 | Normal | stats, was 1000/500 | - |  |
| 265 | 10B5 | Megirus Light | DARK | Fiend | 1500 | 600 | Normal | stats, was 900/600 | - |  |
| 576 | 11F6 | Muse-A | LIGHT | Fairy | 1500 | 900 | Normal | stats, was 850/900 | - |  |
| 114 | 101A | Nightmare Scorpion | EARTH | Insect | 1500 | 800 | Normal | stats, was 900/800 | - |  |
| 522 | 11C0 | Niwatori | EARTH | Winged Beast | 1500 | 800 | Normal | stats, was 900/800 | - |  |
| 45 | 0FD3 | Oscillo Hero #2 | LIGHT | Thunder | 1500 | 500 | Normal | stats, was 1000/500 | - |  |
| 195 | 106D | Penguin Knight | WATER | Aqua | 1500 | 800 | Effect | stats, was 900/800 | - | When this card is sent directly from your Deck to the Graveyard by an opponent's card effect, combine your Graveyard cards with your own Deck, shuffle them and form a new Deck. |
| 919 | 13D1 | Roboyarou | EARTH | Machine | 1500 | 450 | Normal | stats, was 900/450 | - |  |
| 242 | 109D | Root Water | WATER | Fish | 1500 | 800 | Normal | stats, was 900/800 | - |  |
| 5 | 0FAB | Ryu-Kishin | DARK | Fiend | 1500 | 500 | Normal | stats, was 1000/500 | - |  |
| 401 | 1144 | Shovel Crusher | EARTH | Machine | 1500 | 1200 | Normal | stats, was 900/1200 | - |  |
| 221 | 1088 | Skull Stalker | DARK | Warrior | 1500 | 800 | Normal | stats, was 900/800 | - |  |
| 160 | 1048 | Tainted Wisdom | DARK | Fiend | 1500 | 800 | Effect | stats, was 1250/800 | - | When this card is changed from Attack Position to Defense Position, shuffle your own Deck. |
| 202 | 1074 | Twin Long Rods #1 | WATER | Aqua | 1500 | 700 | Normal | stats, was 900/700 | Bandit x1 |  |
| 214 | 1080 | Two-Mouth Darkruler | EARTH | Dinosaur | 1500 | 700 | Normal | stats, was 900/700 | Bandit x1 |  |
| 261 | 10B1 | Unknown Warrior of Fiend | DARK | Warrior | 1500 | 500 | Normal | stats, was 1000/500 | - |  |
| 234 | 1095 | Vishwar Randi | DARK | Warrior | 1500 | 700 | Normal | stats, was 900/700 | Bandit x1 |  |
| 238 | 1099 | Water Element | WATER | Aqua | 1500 | 700 | Normal | stats, was 900/700 | - |  |
| 291 | 10D0 | Wicked Dragon with the Ersatz Head | WIND | Dragon | 1500 | 900 | Normal | stats, was 900/900 | - |  |
| 223 | 108A | Wood Remains | DARK | Zombie | 1500 | 900 | Normal | stats, was 1000/900 | - |  |
| 176 | 105A | Arlownay | EARTH | Plant | 1450 | 1000 | Normal | stats, was 800/1000 | - |  |
| 909 | 13B6 | Boneheimer | WATER | Aqua | 1450 | 400 | Normal | stats, was 850/400 | - |  |
| 467 | 1187 | Burglar | EARTH | Beast | 1450 | 800 | Normal | stats, was 850/800 | - |  |
| 248 | 10A3 | Fairywitch | DARK | Spellcaster | 1450 | 1000 | Normal | stats, was 800/1000 | Mai x1 |  |
| 569 | 11EF | Mechanical Snail | DARK | Machine | 1450 | 1000 | Normal | stats, was 800/1000 | - |  |
| 173 | 1057 | Monsturtle | WATER | Aqua | 1450 | 1000 | Normal | stats, was 800/1000 | - |  |
| 276 | 10C0 | Mystical Sheep #2 | EARTH | Beast | 1450 | 1000 | Normal | stats, was 800/1000 | Mai x1 |  |
| 490 | 119F | Prisman | LIGHT | Rock | 1450 | 1000 | Normal | stats, was 800/1000 | Mai x1 |  |
| 590 | 1204 | Twin Long Rods #2 | WATER | Aqua | 1450 | 700 | Normal | stats, was 850/700 | - |  |
| 574 | 11F4 | Beaked Snake | EARTH | Reptile | 1400 | 900 | Normal | stats, was 800/900 | Mako x1 |  |
| 111 | 1017 | Dark Gray | EARTH | Beast | 1400 | 900 | Normal | stats, was 800/900 | - |  |
| 449 | 1175 | Electric Snake | LIGHT | Thunder | 1400 | 900 | Effect | stats, was 800/900 | - | When this card is sent directly from your hand to the Graveyard by your opponent's card effect, you can draw 2 cards from your Deck. |
| 1020 | 1488 | Gilasaurus | EARTH | Dinosaur | 1400 | 400 | Effect | - | - | You may treat the Normal Summon of this card as a Special Summon. If you select Special Summon, your opponent may select a Monster Card from his/her Graveyard and Special Summon the monster to the field. |
| 293 | 10D2 | Kurama | WIND | Winged Beast | 1400 | 800 | Normal | stats, was 800/800 | Mako x1 |  |
| 153 | 1041 | Larvas | EARTH | Beast | 1400 | 1000 | Normal | stats, was 800/1000 | - |  |
| 518 | 11BC | Minar | EARTH | Insect | 1400 | 750 | Effect | stats, was 850/750 | - | When this card is sent directly from your hand to the Graveyard by your opponent's card effect, inflict 1000 points of Direct Damage to your opponent's Life Points. |
| 626 | 1228 | Mystical Sheep #1 | EARTH | Beast | 1400 | 900 | Effect | stats, was 1150/900 | - | You can substitute this card for any 1 Fusion-Material Monster. You cannot substitute for any other Fusion-Material Monsters in the current Fusion. |
| 141 | 1035 | Necrolancer the Timelord | DARK | Spellcaster | 1400 | 900 | Normal | stats, was 800/900 | Mako x1 |  |
| 564 | 11EA | Patrol Robo | EARTH | Machine | 1400 | 900 | Effect | stats, was 1100/900 | - | During your Standby Phase, you can look at 1 face-down card that's been Set by your opponent as long as this card remains face-up on the field. |
| 967 | 141C | Science Soldier | DARK | Warrior | 1400 | 800 | Normal | stats, was 800/800 | Mako x1 |  |
| 184 | 1062 | Synchar | EARTH | Beast | 1400 | 900 | Normal | stats, was 800/900 | Mako x1 |  |
| 259 | 10AF | The Furious Sea King | WATER | Aqua | 1400 | 700 | Normal | stats, was 800/700 | Mako x1 |  |
| 146 | 103A | The Shadow Who Controls the Dark | DARK | Fiend | 1400 | 700 | Normal | stats, was 800/700 | Mako x1 |  |
| 263 | 10B3 | Versago the Destroyer | DARK | Fiend | 1400 | 900 | Effect | stats, was 1100/900 | - | You can substitute this card for any 1 Fusion-Material Monster. You cannot substitute for any other Fusion-Material Monsters in the current Fusion. |
| 98 | 100A | Battle Warrior | EARTH | Warrior | 1300 | 1000 | Normal | stats, was 700/1000 | - |  |
| 142 | 1036 | Djinn the Watcher of the Wind | WIND | Spellcaster | 1300 | 900 | Normal | stats, was 700/900 | Bonz x1 |  |
| 985 | 1452 | Fairy Guardian | WIND | Fairy | 1300 | 1000 | Effect | stats, was 1000/1000 | - | Offer this face-up card as a Tribute to return 1 Spell Card sent to your Graveyard by your opponent during this turn to the bottom of your Deck. |
| 74 | 0FF0 | Giant Soldier of Stone | EARTH | Rock | 1300 | 2000 | Normal | - | Mako x1 |  |
| 106 | 1012 | Graveyard and the Hand of Invitation | DARK | Zombie | 1300 | 900 | Normal | stats, was 700/900 | Bonz x1 |  |
| 464 | 1184 | Insect Soldiers of the Sky | WIND | Insect | 1300 | 800 | Effect | stats, was 1000/800 | - | The ATK of this card increases by 1000 points whenever it attacks a WIND monster. |
| 254 | 10AA | Lunar Queen Elzaim | LIGHT | Fairy | 1300 | 1100 | Normal | stats, was 750/1100 | - |  |
| 1023 | 148C | Maryokutai | WATER | Aqua | 1300 | 900 | Effect | stats, was 900/900 | - | The effect of this card can only be applied during your opponent's turn. When your opponent activates a Spell Card, offer this face-up card as a Tribute to negate the activation of the Spell Card and destroy it. |
| 127 | 1027 | Nemuriko | DARK | Spellcaster | 1300 | 700 | Normal | stats, was 800/700 | - |  |
| 588 | 1202 | Obese Marmot of Nefariousness | EARTH | Beast | 1300 | 800 | Normal | stats, was 750/800 | - |  |
| 1045 | 14BA | Skull Knight #2 | DARK | Fiend | 1300 | 1200 | Effect | stats, was 1000/1200 | - | If you Tribute Summon a Fiend-Type monster by offering this monster as a Tribute, you can Special Summon one "Skull Knight #2" from your Deck in face-up Attack or Defense Position. Your Deck should then be shuffled. |
| 235 | 1096 | The Drdek | DARK | Fiend | 1300 | 800 | Normal | stats, was 700/800 | Bonz x1 |  |
| 488 | 119D | Turtle Raccoon | WATER | Aqua | 1300 | 900 | Normal | stats, was 700/900 | Bonz x1 |  |
| 404 | 1147 | Blast Juggler | FIRE | Machine | 1200 | 900 | Effect | stats, was 800/900 | - | Offer this card as a Tribute during your Standby Phase if face-up to destroy 2 face-up monsters with an ATK of 1000 or less. |
| 465 | 1185 | Cockroach Knight | EARTH | Insect | 1200 | 900 | Effect | stats, was 800/900 | - | When this card has been sent to the Graveyard, it is returned to the top of the Deck. |
| 287 | 10CC | Dragoness the Wicked Knight | WIND | Warrior | 1200 | 900 | Fusion | - | - | "Armaill" + "One-Eyed Shield Dragon" |
| 118 | 101E | Dream Clown | EARTH | Warrior | 1200 | 900 | Effect | - | - | When this card is changed from Attack Position to Defense Position, select and destroy 1 monster on your opponent's side of the field. |
| 594 | 1208 | Electric Lizard | EARTH | Thunder | 1200 | 800 | Effect | stats, was 850/800 | - | A non Zombie-Type monster attacking "Electric Lizard" cannot attack on its following turn. |
| 183 | 1061 | Gate Deeg | DARK | Beast | 1200 | 800 | Normal | stats, was 700/800 | - |  |
| 180 | 105E | Genin | LIGHT | Spellcaster | 1200 | 900 | Normal | stats, was 600/900 | - |  |
| 245 | 10A0 | Hyo | WATER | Warrior | 1200 | 1200 | Normal | stats, was 800/1200 | - |  |
| 101 | 100D | Job-Change Mirror | DARK | Fiend | 1200 | 1300 | Normal | stats, was 800/1300 | Bonz x1 |  |
| 437 | 1169 | Kanikabuto | WATER | Aqua | 1200 | 900 | Normal | stats, was 650/900 | - |  |
| 145 | 1039 | Monster Egg | EARTH | Warrior | 1200 | 900 | Normal | stats, was 600/900 | - |  |
| 204 | 1076 | Petit Angel | LIGHT | Fairy | 1200 | 900 | Normal | stats, was 600/900 | Weevil x1 |  |
| 260 | 10B0 | Princess of Tsurugi | WIND | Warrior | 1200 | 700 | Effect | stats, was 900/700 | - | FLIP: Inflicts 500 points of Direct Damage to your opponent's Life Points for each Spell and Trap Card your opponent has on the field. |
| 960 | 1415 | Red-Moon Baby | DARK | Zombie | 1200 | 1000 | Effect | stats, was 700/1000 | - | A monster destroyed by this card can be Special Summoned in face-up Attack or Defense Position at the end of the Battle Phase to your side of the field. |
| 28 | 0FC2 | Rock Ogre Grotto #1 | EARTH | Rock | 1200 | 1200 | Normal | stats, was 800/1200 | Bonz x1 |  |
| 251 | 10A7 | Stone Armadiller | EARTH | Rock | 1200 | 1200 | Normal | stats, was 800/1200 | - |  |
| 256 | 10AC | The Little Swordsman of Aile | WATER | Warrior | 1200 | 1300 | Effect | stats, was 800/1300 | - | Offer 1 monster on your side of the field as a Tribute to increase this monster's ATK by 700 points until the end of the turn. |
| 112 | 1018 | White Magical Hat | LIGHT | Spellcaster | 1200 | 700 | Effect | stats, was 1000/700 | Marik Ishtar x2, Yami Marik x3 | When this card inflicts damage to your opponent's Life Points, 1 card must be discarded randomly from your opponent's hand to the Graveyard. |
| 230 | 1091 | Wodan the Resident of the Forest | EARTH | Warrior | 1200 | 1200 | Effect | stats, was 900/1200 | - | Increase this card's ATK by 100 points for every Plant-Type monster that is face-up on the field. |
| 226 | 108D | Wood Clown | EARTH | Warrior | 1200 | 1200 | Normal | stats, was 800/1200 | Bonz x1 |  |
| 168 | 1052 | Armaill | EARTH | Warrior | 1100 | 1300 | Normal | stats, was 700/1300 | Espa x1, Weevil x1 |  |
| 1086 | 1523 | Gora Turtle | WATER | Aqua | 1100 | 1100 | Effect | - | - | As long as this card remains face-up on the field, monsters with an ATK of 1900 or more cannot attack. |
| 217 | 1083 | Kumootoko | EARTH | Insect | 1100 | 1400 | Normal | stats, was 700/1400 | Weevil x1 |  |
| 289 | 10CE | One-Eyed Shield Dragon | WIND | Dragon | 1100 | 1300 | Normal | stats, was 700/1300 | Espa x1, Weevil x1 |  |
| 257 | 10AD | Rock Ogre Grotto #2 | EARTH | Rock | 1100 | 1400 | Normal | stats, was 700/1400 | Weevil x1 |  |
| 139 | 1033 | Spiked Snail | DARK | Insect | 1100 | 1300 | Normal | stats, was 700/1300 | Weevil x1 |  |
| 585 | 11FF | Tenderness | LIGHT | Fairy | 1100 | 1400 | Normal | stats, was 700/1400 | Weevil x1 |  |
| 958 | 1413 | 4-Starred Ladybug of Doom | WIND | Insect | 1000 | 1200 | Effect | stats, was 800/1200 | Weevil x3 | FLIP: Destroys all face-up Level 4 monsters on your opponent's side of the field. |
| 288 | 10CD | Bio Plant | DARK | Fiend | 1000 | 1300 | Normal | stats, was 600/1300 | Espa x1 |  |
| 860 | 136A | Bubonic Vermin | EARTH | Beast | 1000 | 600 | Effect | stats, was 900/600 | - | FLIP: You can take 1 "Bubonic Vermin" card from your Deck and Special Summon it on the field in face-down Defense Position. The Deck is then shuffled. |
| 1101 | 1535 | Cobraman Sakuzy | EARTH | Reptile | 1000 | 1400 | Effect | stats, was 800/1400 | - | You can flip this card into face-down Defense Position once per turn during your Main Phase. When this card is flipped face-up, you may look at all Set Spell and Trap Cards on your opponent's side of the field and then return them to their original position. |
| 169 | 1053 | Dark Prisoner | DARK | Fiend | 1000 | 1000 | Normal | stats, was 600/1000 | Espa x1 |  |
| 1100 | 1533 | Des Lacooda | EARTH | Zombie | 1000 | 600 | Effect | stats, was 500/600 | - | You can flip this card into face-down Defense Position once per turn during your Main Phase. When this card is Flip Summoned, you may draw one card from your Deck. |
| 21 | 0FBB | Exodia the Forbidden One | DARK | Spellcaster | 1000 | 1000 | Effect | - | Trusdale x1, Rare Hunter x1, Simon x1 | An automatic victory can be declared by the player whose hand contains this card together with the Left Leg/Right Leg/Left Arm/Right Arm of the Forbidden One. |
| 211 | 107D | Flame Ghost | DARK | Zombie | 1000 | 800 | Fusion | - | - | "Skull Servant" + "Dissolverock" |
| 1118 | 1586 | Gravekeeper's Curse | DARK | Spellcaster | 1000 | 800 | Effect | stats, was 800/800 | - | When this monster is Normal Summoned, Flip Summoned, or Special Summoned, 500 points of Direct Damage are caused to your opponent's Life Points. |
| 1121 | 1589 | Gravekeeper's Vassal | DARK | Spellcaster | 1000 | 500 | Effect | stats, was 700/500 | - | The Battle Damage this card causes to your opponent's Life Points is treated as its Effect Damage. |
| 570 | 11F0 | Greenkappa | DARK | Warrior | 1000 | 900 | Effect | stats, was 650/900 | - | FLIP : Select 2 face-down Spell or Trap Cards on the field and destroy them. |
| 956 | 1411 | Hayabusa Knight | EARTH | Warrior | 1000 | 700 | Effect | - | - | This monster can attack twice during the same Battle Phase. |
| 813 | 1337 | Karate Man | EARTH | Warrior | 1000 | 1000 | Effect | - | - | Once per turn, the original ATK of this card can be doubled. When this effect is applied, the card is immediately destroyed at the end of the turn. |
| 920 | 13D7 | Lightning Conger | WATER | Thunder | 1000 | 750 | Normal | stats, was 350/750 | Espa x1 |  |
| 159 | 1047 | M-Warrior #2 | EARTH | Warrior | 1000 | 1000 | Normal | stats, was 500/1000 | Espa x1 |  |
| 29 | 0FC3 | Mountain Warrior | EARTH | Beast-Warrior | 1000 | 1000 | Normal | stats, was 600/1000 | Espa x1 |  |
| 918 | 13D0 | Robolady | EARTH | Machine | 1000 | 900 | Normal | stats, was 450/900 | Espa x1 |  |
| 48 | 0FD6 | Sangan | DARK | Fiend | 1000 | 600 | Effect | search limit 1500 -> 1700 | Trusdale x1, Yugi x1, Espa x2, Weevil x1, Rare Hunter x3, Simon x3 | When this card is sent from the field to the Graveyard, move 1 monster with an ATK of 1700 or less from your Deck to your hand. Your Deck is then shuffled. |
| 1013 | 1481 | Summoner of Illusions | LIGHT | Spellcaster | 1000 | 900 | Effect | stats, was 800/900 | - | FLIP: Offer 1 monster on your side of the field as a Tribute (excluding this monster). Special Summon 1 Fusion Monster Card from your Fusion Deck. The Fusion Monster is destroyed at the end of the turn this card is activated. |
| 1092 | 152B | Swarm of Locusts | DARK | Insect | 1000 | 500 | Effect | - | - | You can flip this card into face-down Defense Position once per turn during your Main Phase. When this card is Flip Summoned, you can destroy one Spell or Trap Card on your opponent's side of the field. |
| 1091 | 152A | Swarm of Scarabs | DARK | Insect | 1000 | 1000 | Effect | stats, was 500/1000 | - | You can flip this card into face-down Defense Position once per turn during your Main Phase. When this card is Flip Summoned, you can destroy one monster on your opponent's side of the field. |
| 703 | 1297 | Swordsman of Landstar | EARTH | Warrior | 1000 | 1200 | Normal | stats, was 500/1200 | Espa x1 |  |
| 258 | 10AE | Wing Egg Elf | LIGHT | Fairy | 1000 | 1300 | Normal | stats, was 500/1300 | Espa x1 |  |
| 1122 | 1591 | Yomi Ship | WATER | Aqua | 1000 | 1400 | Effect | stats, was 800/1400 | - | When the Yomi Ship is sent to the Graveyard as a result of battle, you can destroy the monster by whom the Ship was destroyed. |
| 807 | 1331 | Cyber Jar | DARK | Rock | 900 | 900 | Effect | - | Maximillion x1, Odion x1, Marik Ishtar x1, Yami Marik x1, Yami Yugi x1 | FLIP: Destroys all monsters on the field (including this monster). Both players then pick up (not Draw) 5 cards from the top of their respective Decks and show the cards to each other. Immediately Special Summon any Monster Cards of Level 4 or lower among them on the field in face-up Attack Position or face-down Defense Position. The rest of the cards picked up are placed in the players' hands. |
| 185 | 1063 | Fusionist | EARTH | Beast | 900 | 700 | Fusion | - | - | "Petit Angel" + "Mystical Sheep #2" |
| 859 | 1369 | Morphing Jar #2 | EARTH | Rock | 800 | 700 | Effect | - | Marik Ishtar x1, Yami Marik x2 | FLIP: Return all Monster Cards on the field to their respective Decks and shuffle them. You and your opponent then pick up cards until you both have the same number of Monster Cards (Level 4 or lower) that were returned to each Deck. Special Summon the monsters on the field in face-down Defense Position. Any other cards picked up are discarded to the Graveyard. |
| 1071 | 14FE | Inaba White Rabbit | EARTH | Beast | 700 | 500 | Effect | - | - | This card cannot be Special Summoned. It can be Normal Summoned, Flip Summoned or flipped face-up, and will return to its owner's hand during the End Phase of the relevant turn. This monster causes Direct Damage to your opponent's Life Points. |
| 908 | 13B3 | Servant of Catabolism | LIGHT | Aqua | 700 | 500 | Effect | - | - | This monster may cause Direct Damage to your opponent's Life Points. |
| 267 | 10B7 | Ancient Tree of Enlightenment | EARTH | Plant | 600 | 1500 | Normal | - | Ryou x1 |  |
| 34 | 0FC8 | Saggi the Dark Clown | DARK | Spellcaster | 600 | 1500 | Normal | - | Ryou x1 |  |
| 1070 | 14FB | Fiber Jar | EARTH | Plant | 500 | 500 | Effect | - | - | Flip: The cards on the field, in both players' hands, in the Graveyard and in both Decks are shuffled together.  Both players then draw five cards each from the resulting Deck. |
| 268 | 10B8 | Green Phantom King | EARTH | Plant | 500 | 1600 | Normal | - | Tristan x1 |  |
| 921 | 13DE | Spherous Lady | EARTH | Rock | 400 | 1400 | Normal | - | Tea x1 |  |
| 271 | 10BB | Gorgon Egg | DARK | Fiend | 300 | 1300 | Normal | - | - |  |
| 154 | 1042 | Hard Armor | EARTH | Warrior | 300 | 1200 | Normal | - | - |  |
| 1123 | 1596 | Spirit Reaper | DARK | Zombie | 300 | 200 | Effect | - | - | This monster can never be destroyed as a result of battle, although damage calculation is carried out normally. However, when this card is specifically designated as a target of the effect of a Spell, Trap, or Effect Monster Card, it is immediately destroyed. When the Spirit Reaper causes Battle Damage to your opponent's Life Points, your opponent must select one card at random from their hand and send it to the Graveyard. |
| 1097 | 1530 | Dice Jar | LIGHT | Rock | 200 | 300 | Effect | - | - | Flip: Both players roll a six-sided die once. The player with the lowest number takes Direct Damage to their Life Points equal to their opponent's result x 500. However, if the winning result is a six, the loser takes 6000 points of Direct Damage. If the results are the same, both players roll again. |
| 40 | 0FCE | Dragon Piper | FIRE | Pyro | 200 | 1800 | Effect | - | - | FLIP: Destroys "Dragon Capture Jar", and turns all face-up Dragon-Type monsters to Attack Position. |
| 1011 | 147F | Jowgen the Spiritualist | LIGHT | Spellcaster | 200 | 1300 | Effect | - | - | Randomly discard 1 card from your hand to the Graveyard to destroy all Special Summoned monsters on the field. In addition, as long as this card remains face-up on the field, no monsters can be Special Summoned. |
| 808 | 1332 | Banisher of the Light | LIGHT | Fairy | 100 | 2000 | Effect | - | - | As long as this card remains face-up on the field, any card sent to the Graveyard is removed from play. |
| 822 | 1340 | Ceremonial Bell | LIGHT | Spellcaster | 0 | 1850 | Effect | - | - | As long as this card remains face-up on the field, you and your opponent must show your respective hands to each other. |
| 72 | 0FEE | Cocoon of Evolution | EARTH | Insect | 0 | 2000 | Effect | - | - | You may treat this card as an Equip Spell Card on a face-up "Petit Moth" on the field. When equipped, the ATK and DEF of "Petit Moth" becomes the same as "Cocoon of Evolution". |
| 983 | 1450 | Spirit of the Breeze | WIND | Fairy | 0 | 1800 | Effect | - | - | As long as this card remains on your side of the field in face-up Attack Position, increase your Life Points by 1000 points during each of your Standby Phases. |

## Level 4 (259)

| Slot | ID | Name | Attribute | Type | ATK | DEF | Kind | Changed | Used by | Effect text |
|---|---|---|---|---|---|---|---|---|---|---|
| 964 | 1419 | Goblin Attack Force | EARTH | Warrior | 2300 | 0 | Effect | - | Tristan x1, Joey x2, Seto x3, Shadi x3, Duel x3 | When this card attacks, it is changed to Defense Position at the end of the Battle Phase. This position cannot be changed during your next turn. |
| 356 | 1115 | Jirai Gumo | EARTH | Insect | 2200 | 100 | Effect | - | Weevil x2 | When you attack with this card, toss a coin and call it. If you call it right, attack normally. If you call it wrong, reduce your Life Points by half before attacking. |
| 1009 | 147D | Zombyra the Dark | DARK | Warrior | 2100 | 500 | Effect | - | Joey x2 | This card cannot attack a player directly. Each time this card destroys a monster in battle, decrease the ATK of this card by 200 points. |
| 819 | 133D | Boar Soldier | EARTH | Beast-Warrior | 2000 | 500 | Effect | - | - | This card can only be summoned by a Flip Summon. If summoned by a Normal Summon, the card is destroyed. If your opponent has 1 or more monsters under his/her control, the ATK of this card is decreased by 1000 points. |
| 1061 | 14DB | Cave Dragon | WIND | Dragon | 2000 | 100 | Effect | - | - | The Cave Dragon cannot be Normal Summoned if there are any other monsters on your side of the field. Also, it cannot attack unless there is at least one other Dragon-Type monster on your side of the field. |
| 535 | 11CD | Dark Elf | DARK | Spellcaster | 2000 | 800 | Effect | - | Ishizu x2 | This card requires a cost of 1000 of your own Life Points to attack. |
| 812 | 1336 | Flash Assailant | DARK | Fiend | 2000 | 2000 | Effect | - | - | Decrease the ATK and DEF of this card by 400 points for every card in your hand. |
| 928 | 13E8 | Nuvia the Wicked | DARK | Fiend | 2000 | 800 | Effect | - | - | If this monster is Summoned by a Normal Summon, it is destroyed. The ATK of this card is decreased by 200 points for each monster on your opponent's side of the field. |
| 699 | 128F | Panther Warrior | EARTH | Beast-Warrior | 2000 | 1600 | Effect | - | Joey x1 | This card cannot attack unless you offer 1 of your monsters on the field as a Tribute. |
| 1073 | 1500 | Susa Soldier | EARTH | Thunder | 2000 | 1600 | Effect | - | - | This card cannot be Special Summoned. It can be Normal Summoned, Flip Summoned or flipped face-up, and will return to its owner's hand during the End Phase of the relevant turn. When calculating damage, the final Battle Damage this card would normally cause to your opponent's Life Points is halved. |
| 977 | 144A | The Unfriendly Amazon | EARTH | Warrior | 2000 | 1000 | Effect | - | - | Offer 1 of your monsters on the field as a Tribute (excluding this monster) during each of your Standby Phases. If you cannot, this card is destroyed. Monsters used for a Tribute Summon or that are offered as Tributes due to other cards' effects are excluded. |
| 516 | 11BA | Gemini Elf | EARTH | Spellcaster | 1900 | 900 | Normal | - | Yugi x2, Duel x3, Yami Yugi x3 |  |
| 402 | 1145 | Mechanicalchaser | DARK | Machine | 1900 | 800 | Normal | stats, was 1850/800 | Bandit x2 |  |
| 906 | 13AD | Slate Warrior | WIND | Fiend | 1900 | 400 | Effect | - | Ryou x1, Bonz x1, Maximillion x1, Umbra & Lumis x1, Strings x1, Odion x1, Marik Ishtar x1, Seto x1, Shadi x1, Simon x3, Yami Bakura x1, Duel x3, Yami Yugi x3 | FLIP: Increase the ATK/DEF of this card by 500 points. Any monster that destroys this card must decrease its ATK and DEF by 500 points. |
| 1058 | 14D6 | Spear Dragon | WIND | Dragon | 1900 | 0 | Effect | - | Joey x3, Strings x3, Odion x3, Seto x3, Simon x3, Duel x3 | If this card attacks with an ATK that is higher than the DEF of your opponent's Defense Position monster, the difference is caused as Battle Damage to your opponent's Life Points. After this card has attacked it is changed to Defense Position at the end of the Damage Step. |
| 1138 | 163F | Swallowtail Spike Lizard | WATER | Reptile | 1900 | 700 | Effect | - | - | When this card is Normal Summoned, Flip Summoned, or Special Summoned, your Life Points are increased by 1000. If this card is destroyed and sent to the Graveyard, it causes 2000 points of Direct Damage to your Life Points. |
| 901 | 13A4 | Thunder Nyan Nyan | LIGHT | Thunder | 1900 | 800 | Effect | - | - | If there is a non-Light monster face-up on your side of the field, this card is immediately destroyed. |
| 134 | 102E | Volt Manta | WIND | Thunder | 1900 | 600 | Normal | NEW CARD (slot of Witty Phantom) | - |  |
| 886 | 138C | Vorse Raider | DARK | Beast-Warrior | 1900 | 1200 | Normal | - | Maximillion x3, Umbra & Lumis x3, Strings x3, Marik Ishtar x3, Seto x3, Shadi x3, Duel x3 |  |
| 426 | 115E | 7 Colored Fish | WATER | Fish | 1800 | 800 | Normal | - | Mako x3 |  |
| 523 | 11C1 | Crimson Avenger | FIRE | Warrior | 1800 | 1200 | Effect | NEW CARD (slot of Corroding Shark) | - | When this monster destroys an opponent's monster by battle and sends it to the Graveyard, inflict 500 damage to your opponent. |
| 814 | 1338 | Dark Zebra | EARTH | Beast | 1800 | 400 | Effect | - | - | If this is the only card in your control during your Standby Phase, it is automatically placed in Defense Position. You cannot change the position of this card during the same turn. |
| 717 | 12B2 | Dunames Dark Witch | LIGHT | Fairy | 1800 | 1050 | Normal | - | Ishizu x3 |  |
| 44 | 0FD2 | Ember Fox | FIRE | Beast | 1800 | 1000 | Normal | NEW CARD (slot of Rogue Doll) | - |  |
| 433 | 1165 | Giant Red Seasnake | WATER | Aqua | 1800 | 800 | Normal | - | Mako x3 |  |
| 870 | 1374 | Harpie's Brother | WIND | Winged Beast | 1800 | 600 | Normal | - | Mai x2 |  |
| 988 | 1455 | Hysteric Fairy | LIGHT | Fairy | 1800 | 500 | Effect | - | - | Offer 2 monsters on your side of the field as a Tribute to increase your Life Points by 1000 points. Monsters used for a Tribute Summon or that are offered as Tributes due to other cards' effects are excluded. |
| 1012 | 1480 | Kycoo the Ghost Destroyer | DARK | Spellcaster | 1800 | 700 | Effect | - | - | Each time this card inflicts battle damage to your opponent's Life Points, you can remove up to 2 cards in your opponent's Graveyard from play. In addition, as long as this card remains face-up on the field, your opponent cannot remove any cards in either Graveyard from play. |
| 368 | 1121 | La Jinn the Mystical Genie of the Lamp | DARK | Fiend | 1800 | 1000 | Normal | - | Bonz x3, Yami Bakura x3 |  |
| 1046 | 14BD | Opticlops | DARK | Fiend | 1800 | 1700 | Normal | - | - |  |
| 507 | 11B1 | The Bistro Butcher | DARK | Fiend | 1800 | 1000 | Effect | - | Bonz x2, Marik Ishtar x3, Yami Bakura x2 | When this card inflicts damage to your opponent, your opponent must draw 2 cards from his/her Deck. |
| 1115 | 1582 | Master Kyonshee | EARTH | Zombie | 1750 | 1000 | Normal | - | - |  |
| 894 | 139B | Abyssal Collector | DARK | Fiend | 1700 | 1000 | Effect | NEW CARD (slot of The Illusory Gentleman) | - | When another monster is sent from your field to your Graveyard, gain 300 Life Points. This effect can only activate once per turn. |
| 78 | 0FF4 | Axe Raider | EARTH | Warrior | 1700 | 1150 | Normal | - | Joey x3 |  |
| 26 | 0FC0 | Battle Ox | EARTH | Beast-Warrior | 1700 | 1000 | Normal | - | - |  |
| 229 | 1090 | Beautiful Headhuntress | EARTH | Warrior | 1700 | 800 | Normal | stats, was 1600/800 | - |  |
| 705 | 129B | Beta The Magnet Warrior | EARTH | Rock | 1700 | 1600 | Normal | - | - |  |
| 620 | 1222 | Blue-Winged Crown | WIND | Winged Beast | 1700 | 1200 | Normal | stats, was 1600/1200 | Mai x2 |  |
| 81 | 0FF7 | Crawling Dragon #2 | EARTH | Dinosaur | 1700 | 1200 | Normal | stats, was 1600/1200 | Rex x3 |  |
| 491 | 11A1 | Crazy Fish | WATER | Fish | 1700 | 1200 | Normal | stats, was 1600/1200 | - |  |
| 984 | 1451 | Dancing Fairy | WIND | Fairy | 1700 | 1000 | Effect | - | - | As long as this card remains on your side of the field in face-up Defense Position, increase your Life Points by 1000 points during each of your Standby Phases. |
| 863 | 136D | Darkfire Soldier #1 | FIRE | Pyro | 1700 | 1150 | Normal | - | - |  |
| 865 | 136F | Darkfire Soldier #2 | FIRE | Pyro | 1700 | 1100 | Normal | - | - |  |
| 609 | 1217 | Fairy of the Fountain | WATER | Aqua | 1700 | 1100 | Normal | stats, was 1600/1100 | - |  |
| 580 | 11FA | Ghoul with an Appetite | DARK | Zombie | 1700 | 1200 | Normal | stats, was 1600/1200 | - |  |
| 955 | 1410 | Girochin Kuwagata | WIND | Insect | 1700 | 1000 | Normal | - | - |  |
| 60 | 0FE2 | Great White | WATER | Fish | 1700 | 800 | Normal | stats, was 1600/800 | - |  |
| 608 | 1216 | High Tide Gyojin | WATER | Aqua | 1700 | 1300 | Normal | stats, was 1650/1300 | - |  |
| 1116 | 1583 | Kabazauls | WATER | Dinosaur | 1700 | 1500 | Normal | - | - |  |
| 892 | 1398 | King Tiger Wanghu | EARTH | Beast | 1700 | 1000 | Effect | - | - | As long as this card remains face-up on the field, all monsters that have been Normal Summoned or Special Summoned (excluding Flip Summon) and have an ATK of 1400 or less will be automatically destroyed. |
| 961 | 1416 | Mad Sword Beast | EARTH | Dinosaur | 1700 | 1200 | Effect | stats, was 1400/1200 | Rex x2 | When this card attacks with an ATK that is higher than the DEF of your opponent's Defense Position monster, inflict the difference as Battle Damage to your opponent's Life Points. |
| 779 | 1313 | Man-Eating Treasure Chest | DARK | Fiend | 1700 | 1000 | Normal | stats, was 1600/1000 | - |  |
| 777 | 1311 | Neo the Magic Swordsman | LIGHT | Spellcaster | 1700 | 1000 | Normal | - | - |  |
| 366 | 111F | Ryu-Kishin Powered | DARK | Fiend | 1700 | 1200 | Normal | stats, was 1600/1200 | - |  |
| 962 | 1417 | Skull Mariner | WATER | Warrior | 1700 | 900 | Normal | stats, was 1600/900 | - |  |
| 1016 | 1484 | Spirit of Flames | FIRE | Pyro | 1700 | 1000 | Effect | - | - | This card can only be Special Summoned by removing 1 FIRE monster in your Graveyard from play. Increase the ATK of this monster by 300 points during your Battle Phase. |
| 448 | 1174 | The Immortal of Thunder | LIGHT | Thunder | 1700 | 1300 | Effect | stats, was 1500/1300 | - | FLIP: You gain 3000 Life Points. After this card is flipped, you lose 5000 Life Points when it is sent from the field to the Graveyard. |
| 1018 | 1486 | The Rock Spirit | EARTH | Rock | 1700 | 1000 | Effect | - | - | This monster can only be Special Summoned by removing 1 EARTH monster in your Graveyard from play. Increase the ATK of this monster by 300 points during your opponent's Battle Phase. |
| 32 | 0FC6 | Two-Headed King Rex | EARTH | Dinosaur | 1700 | 1200 | Normal | stats, was 1600/1200 | Rex x3 |  |
| 1051 | 14C8 | Warrior Dai Grepher | EARTH | Warrior | 1700 | 1600 | Normal | - | - |  |
| 893 | 139A | Wolf Axwielder | EARTH | Beast-Warrior | 1700 | 1000 | Normal | stats, was 1650/1000 | - |  |
| 778 | 1312 | Baron of the Fiend Sword | DARK | Fiend | 1670 | 800 | Normal | stats, was 1550/800 | - |  |
| 10 | 0FB0 | Blackland Fire Dragon | DARK | Dragon | 1670 | 800 | Normal | stats, was 1500/800 | - |  |
| 440 | 116C | Destroyer Golem | EARTH | Rock | 1670 | 1000 | Normal | stats, was 1500/1000 | - |  |
| 869 | 1373 | Flying Kamakiri #2 | WIND | Insect | 1670 | 800 | Normal | stats, was 1500/800 | - |  |
| 925 | 13E5 | Grand Tiki Elder | DARK | Fiend | 1670 | 800 | Normal | stats, was 1500/800 | Umbra & Lumis x2 |  |
| 269 | 10B9 | Ground Attacker Bugroth | EARTH | Machine | 1670 | 1000 | Normal | stats, was 1500/1000 | - |  |
| 631 | 122D | Hyosube | WATER | Aqua | 1670 | 900 | Normal | stats, was 1500/900 | - |  |
| 275 | 10BF | Mystic Clown | DARK | Fiend | 1670 | 1000 | Normal | stats, was 1500/1000 | - |  |
| 452 | 1178 | Skull Red Bird | WIND | Winged Beast | 1670 | 1200 | Normal | stats, was 1550/1200 | Mai x2 |  |
| 80 | 0FF6 | Uraby | EARTH | Dinosaur | 1670 | 800 | Normal | stats, was 1500/800 | - |  |
| 583 | 11FD | Violent Rain | WATER | Aqua | 1670 | 800 | Normal | stats, was 1550/800 | - |  |
| 708 | 129F | Alligator's Sword | EARTH | Beast | 1660 | 1200 | Normal | stats, was 1500/1200 | Joey x3 |  |
| 419 | 1157 | Ancient Elf | LIGHT | Spellcaster | 1660 | 1200 | Normal | stats, was 1450/1200 | - |  |
| 51 | 0FD9 | Armored Lizard | EARTH | Reptile | 1660 | 1200 | Normal | stats, was 1500/1200 | - |  |
| 352 | 1111 | Fairy's Gift | LIGHT | Spellcaster | 1660 | 1000 | Normal | stats, was 1400/1000 | - |  |
| 123 | 1023 | Faith Bird | WIND | Winged Beast | 1660 | 1100 | Normal | stats, was 1500/1100 | Mai x2 |  |
| 220 | 1087 | Fiend Sword | DARK | Warrior | 1660 | 800 | Normal | stats, was 1400/800 | - |  |
| 701 | 1291 | Gazelle the King of Mythical Beasts | EARTH | Beast | 1660 | 1200 | Normal | stats, was 1500/1200 | - |  |
| 633 | 122F | Hibikime | EARTH | Warrior | 1660 | 1000 | Normal | stats, was 1450/1000 | - |  |
| 66 | 0FE8 | Kojikocy | EARTH | Warrior | 1660 | 1200 | Normal | stats, was 1500/1200 | - |  |
| 31 | 0FC5 | Koumori Dragon | DARK | Dragon | 1660 | 1200 | Normal | stats, was 1500/1200 | - |  |
| 615 | 121D | Maiden of the Moonlight | LIGHT | Spellcaster | 1660 | 1300 | Normal | stats, was 1500/1300 | - |  |
| 927 | 13E7 | Melchid the Four-Face Beast | DARK | Fiend | 1660 | 1200 | Normal | stats, was 1500/1200 | - |  |
| 581 | 11FB | Pale Beast | EARTH | Beast | 1660 | 1200 | Normal | stats, was 1500/1200 | - |  |
| 905 | 13AC | Souleater | EARTH | Fish | 1660 | 0 | Normal | stats, was 1200/0 | - |  |
| 342 | 1107 | Takriminos | WATER | Sea Serpent | 1660 | 1200 | Normal | stats, was 1500/1200 | - |  |
| 565 | 11EB | Takuhee | WIND | Winged Beast | 1660 | 1000 | Normal | stats, was 1450/1000 | - |  |
| 36 | 0FCA | The Snake Hair | DARK | Zombie | 1660 | 1200 | Normal | stats, was 1500/1200 | - |  |
| 527 | 11C5 | Tongyo | WATER | Fish | 1660 | 800 | Normal | stats, was 1350/800 | - |  |
| 416 | 1154 | Water Magician | WATER | Aqua | 1660 | 1000 | Normal | stats, was 1400/1000 | - |  |
| 614 | 121C | Ancient Lizard Warrior | EARTH | Reptile | 1650 | 1100 | Normal | stats, was 1400/1100 | Shadi x1 |  |
| 495 | 11A5 | Bean Soldier | EARTH | Plant | 1650 | 1300 | Normal | stats, was 1400/1300 | - |  |
| 534 | 11CC | Behegon | WATER | Aqua | 1650 | 1000 | Normal | stats, was 1350/1000 | Shadi x1 |  |
| 498 | 11A8 | Brave Scizzar | DARK | Machine | 1650 | 1000 | Normal | stats, was 1300/1000 | - |  |
| 41 | 0FCF | Celtic Guardian | EARTH | Warrior | 1650 | 1200 | Normal | stats, was 1400/1200 | - |  |
| 867 | 1371 | Cyber Falcon | WIND | Machine | 1650 | 1200 | Normal | stats, was 1400/1200 | - |  |
| 290 | 10CF | Cyber Soldier of Darkworld | DARK | Machine | 1650 | 1200 | Normal | stats, was 1400/1200 | - |  |
| 627 | 1229 | Disk Magician | DARK | Machine | 1650 | 1000 | Normal | stats, was 1350/1000 | Shadi x1 |  |
| 284 | 10C9 | Fireyarou | FIRE | Pyro | 1650 | 1000 | Normal | stats, was 1300/1000 | - |  |
| 431 | 1163 | Guardian of the Sea | WATER | Aqua | 1650 | 1000 | Normal | stats, was 1300/1000 | - |  |
| 497 | 11A7 | Guardian of the Throne Room | LIGHT | Machine | 1650 | 1600 | Normal | - | Bandit x2 |  |
| 25 | 0FBF | Horn Imp | DARK | Fiend | 1650 | 1000 | Normal | stats, was 1300/1000 | - |  |
| 341 | 1106 | Kanan the Swordmistress | EARTH | Warrior | 1650 | 1400 | Normal | stats, was 1400/1400 | - |  |
| 162 | 104A | Lord of Zemia | DARK | Fiend | 1650 | 1000 | Normal | stats, was 1300/1000 | - |  |
| 147 | 103B | Lord of the Lamp | DARK | Fiend | 1650 | 1200 | Normal | stats, was 1400/1200 | - |  |
| 685 | 127B | Red Archery Girl | WATER | Aqua | 1650 | 1500 | Normal | stats, was 1400/1500 | - |  |
| 115 | 101B | Spirit of the Books | WIND | Winged Beast | 1650 | 1200 | Normal | stats, was 1400/1200 | - |  |
| 117 | 101D | Trial of Nightmare | DARK | Fiend | 1650 | 900 | Normal | stats, was 1300/900 | - |  |
| 244 | 109F | Water Omotics | WATER | Aqua | 1650 | 1200 | Normal | stats, was 1400/1200 | - |  |
| 634 | 1230 | Whiptail Crow | DARK | Fiend | 1650 | 1600 | Normal | - | - |  |
| 7 | 0FAD | Winged Dragon, Guardian of the Fortress #1 | WIND | Dragon | 1650 | 1200 | Normal | stats, was 1400/1200 | - |  |
| 912 | 13C5 | Worm Drake | EARTH | Reptile | 1650 | 1500 | Normal | stats, was 1400/1500 | - |  |
| 610 | 1218 | Amazon of the Seas | WATER | Fish | 1640 | 1400 | Normal | stats, was 1300/1400 | - |  |
| 487 | 119C | D. Human | EARTH | Warrior | 1640 | 1100 | Normal | stats, was 1300/1100 | - |  |
| 228 | 108F | Dark Titan of Terror | DARK | Fiend | 1640 | 1100 | Normal | stats, was 1300/1100 | - |  |
| 6 | 0FAC | Feral Imp | DARK | Fiend | 1640 | 1400 | Normal | stats, was 1300/1400 | - |  |
| 579 | 11F9 | Fiend Reflection #1 | WIND | Winged Beast | 1640 | 1400 | Normal | stats, was 1300/1400 | - |  |
| 350 | 110F | Flying Penguin | WATER | Aqua | 1640 | 1000 | Normal | stats, was 1200/1000 | - |  |
| 197 | 106F | Frenzied Panda | EARTH | Beast | 1640 | 1000 | Normal | stats, was 1200/1000 | - |  |
| 959 | 1414 | Gradius | LIGHT | Machine | 1640 | 800 | Normal | stats, was 1200/800 | - |  |
| 591 | 1205 | Great Bill | EARTH | Beast | 1640 | 1300 | Normal | stats, was 1250/1300 | - |  |
| 62 | 0FE4 | Harpie Lady | WIND | Winged Beast | 1640 | 1400 | Normal | stats, was 1300/1400 | Mai x3 |  |
| 3 | 0FA9 | Hitotsu-Me Giant | EARTH | Beast-Warrior | 1640 | 1000 | Normal | stats, was 1200/1000 | - |  |
| 53 | 0FDB | Killer Needle | WIND | Insect | 1640 | 1000 | Normal | stats, was 1200/1000 | - |  |
| 466 | 1186 | Kuwagata Alpha | EARTH | Insect | 1640 | 1000 | Normal | stats, was 1250/1000 | - |  |
| 545 | 11D7 | Lesser Dragon | WIND | Dragon | 1640 | 1000 | Normal | stats, was 1200/1000 | Ishizu x1 |  |
| 161 | 1049 | Lisark | EARTH | Beast | 1640 | 1300 | Normal | stats, was 1300/1300 | - |  |
| 456 | 117C | Magical Ghost | DARK | Zombie | 1640 | 1400 | Normal | stats, was 1300/1400 | - |  |
| 243 | 109E | Master & Expert | EARTH | Beast | 1640 | 1000 | Normal | stats, was 1200/1000 | - |  |
| 442 | 116E | Minomushi Warrior | EARTH | Rock | 1640 | 1200 | Normal | stats, was 1300/1200 | - |  |
| 571 | 11F1 | Mon Larvas | EARTH | Beast | 1640 | 1400 | Normal | stats, was 1300/1400 | - |  |
| 90 | 1001 | Mystic Horseman | EARTH | Beast | 1640 | 1550 | Normal | stats, was 1300/1550 | - |  |
| 592 | 1206 | Shining Friendship | LIGHT | Fairy | 1640 | 1100 | Normal | stats, was 1300/1100 | - |  |
| 443 | 116F | Stone Ghost | EARTH | Rock | 1640 | 1000 | Normal | stats, was 1200/1000 | Ishizu x1 |  |
| 110 | 1016 | That Which Feeds on Life | DARK | Fiend | 1640 | 1000 | Normal | stats, was 1200/1000 | - |  |
| 64 | 0FE6 | Tiger Axe | EARTH | Beast-Warrior | 1640 | 1100 | Normal | stats, was 1300/1100 | - |  |
| 421 | 1159 | Water Girl | WATER | Aqua | 1640 | 1000 | Normal | stats, was 1250/1000 | - |  |
| 536 | 11CE | Winged Dragon, Guardian of the Fortress #2 | WIND | Winged Beast | 1640 | 1000 | Normal | stats, was 1200/1000 | Ishizu x1 |  |
| 530 | 11C8 | Wow Warrior | WATER | Fish | 1640 | 900 | Normal | stats, was 1250/900 | - |  |
| 340 | 1105 | Yaranzo | DARK | Zombie | 1640 | 1500 | Normal | stats, was 1300/1500 | - |  |
| 27 | 0FC1 | Beaver Warrior | EARTH | Beast-Warrior | 1630 | 1500 | Normal | stats, was 1200/1500 | - |  |
| 49 | 0FD7 | Big Insect | EARTH | Insect | 1630 | 1500 | Normal | stats, was 1200/1500 | - |  |
| 236 | 1097 | Dark Assailant | DARK | Zombie | 1630 | 1200 | Normal | stats, was 1200/1200 | - |  |
| 212 | 107E | Dryad | EARTH | Spellcaster | 1630 | 1400 | Normal | stats, was 1200/1400 | - |  |
| 70 | 0FEC | Fiend Kraken | WATER | Aqua | 1630 | 1400 | Normal | stats, was 1200/1400 | - |  |
| 399 | 1142 | Giga-Tech Wolf | FIRE | Machine | 1630 | 1400 | Normal | stats, was 1200/1400 | - |  |
| 54 | 0FDC | Gokibore | EARTH | Insect | 1630 | 1400 | Normal | stats, was 1200/1400 | - |  |
| 46 | 0FD4 | Griffore | EARTH | Beast | 1630 | 1500 | Normal | stats, was 1200/1500 | - |  |
| 71 | 0FED | Jellyfish | WATER | Aqua | 1630 | 1500 | Normal | stats, was 1200/1500 | - |  |
| 519 | 11BD | Kamakiriman | EARTH | Insect | 1630 | 1400 | Normal | stats, was 1150/1400 | - |  |
| 286 | 10CB | Masaki the Legendary Swordsman | EARTH | Warrior | 1630 | 1100 | Normal | stats, was 1100/1100 | - |  |
| 283 | 10C8 | Moon Envoy | LIGHT | Warrior | 1630 | 1000 | Normal | stats, was 1100/1000 | Strings x1 |  |
| 618 | 1220 | Night Lizard | WATER | Aqua | 1630 | 1300 | Normal | stats, was 1150/1300 | - |  |
| 281 | 10C5 | Ogre of the Black Shadow | EARTH | Beast-Warrior | 1630 | 1400 | Normal | stats, was 1200/1400 | - |  |
| 241 | 109C | One Who Hunts Souls | EARTH | Beast-Warrior | 1630 | 1000 | Normal | stats, was 1100/1000 | - |  |
| 149 | 103D | Rhaimundos of the Red Sword | EARTH | Warrior | 1630 | 1300 | Normal | stats, was 1200/1300 | - |  |
| 190 | 1068 | Terra the Terrible | DARK | Fiend | 1630 | 1300 | Normal | stats, was 1200/1300 | - |  |
| 999 | 1463 | The Portrait's Secret | EARTH | Fiend | 1630 | 1500 | Normal | stats, was 1200/1500 | - |  |
| 607 | 1215 | The Thing That Hides in the Mud | EARTH | Rock | 1630 | 1300 | Normal | stats, was 1200/1300 | - |  |
| 700 | 1290 | Three-Headed Geedo | DARK | Fiend | 1630 | 1400 | Normal | stats, was 1200/1400 | - |  |
| 445 | 1171 | Tripwire Beast | EARTH | Thunder | 1630 | 1300 | Normal | stats, was 1200/1300 | - |  |
| 13 | 0FB3 | Tyhone | WIND | Winged Beast | 1630 | 1400 | Normal | stats, was 1200/1400 | - |  |
| 192 | 106A | Arma Knight | WATER | Aqua | 1620 | 1200 | Normal | stats, was 1000/1200 | - |  |
| 373 | 1126 | Dark Rabbit | DARK | Beast | 1620 | 1500 | Normal | stats, was 1100/1500 | Strings x1 |  |
| 587 | 1201 | Fairy Dragon | WIND | Dragon | 1620 | 1200 | Normal | stats, was 1100/1200 | Strings x1 |  |
| 182 | 1060 | Fiend Reflection #2 | LIGHT | Winged Beast | 1620 | 1400 | Normal | stats, was 1100/1400 | Strings x1 |  |
| 231 | 1092 | Guardian of the Labyrinth | EARTH | Warrior | 1620 | 1200 | Normal | stats, was 1000/1200 | - |  |
| 584 | 11FE | Key Mace #2 | DARK | Fiend | 1620 | 1200 | Normal | stats, was 1050/1200 | Strings x1 |  |
| 76 | 0FF2 | Krokodilus | WATER | Reptile | 1620 | 1200 | Normal | stats, was 1100/1200 | Strings x1 |  |
| 460 | 1180 | Sea Kamen | WATER | Aqua | 1620 | 1300 | Normal | stats, was 1100/1300 | Strings x1 |  |
| 604 | 1212 | Snakeyashi | EARTH | Plant | 1620 | 1200 | Normal | stats, was 1000/1200 | - |  |
| 499 | 11A9 | The Statue of Easter Island | EARTH | Rock | 1620 | 1400 | Normal | stats, was 1100/1400 | Strings x1 |  |
| 482 | 1196 | Wilmee | EARTH | Beast | 1620 | 1200 | Normal | stats, was 1000/1200 | - |  |
| 253 | 10A9 | Ancient Sorcerer | DARK | Spellcaster | 1610 | 1300 | Normal | stats, was 1000/1300 | - |  |
| 441 | 116D | Barrel Rock | EARTH | Rock | 1610 | 1300 | Normal | stats, was 1000/1300 | - |  |
| 544 | 11D6 | Invader from Another Dimension | DARK | Fiend | 1610 | 1400 | Normal | stats, was 950/1400 | Umbra & Lumis x1 |  |
| 189 | 1067 | Turtle Tiger | WATER | Aqua | 1610 | 1500 | Normal | stats, was 1000/1500 | - |  |
| 394 | 113C | Yaiba Robo | DARK | Machine | 1610 | 1300 | Normal | stats, was 1000/1300 | - |  |
| 978 | 144B | Amazon Archer | EARTH | Warrior | 1600 | 1000 | Effect | stats, was 1400/1000 | - | Offer 2 monsters on your side of the field as a Tribute to inflict 1200 points of Direct Damage to your opponent's Life Points. Monsters used for a Tribute Summon or that are offered as Tributes due to other cards' effects are excluded. |
| 1017 | 1485 | Aqua Spirit | WATER | Aqua | 1600 | 1200 | Effect | - | - | This card can only be Special Summoned by removing 1 WATER monster in your Graveyard from play. As long as this monster remains face-up on the field, during each of your opponent's Standby Phases, you can change the battle position of 1 of your opponent's face-up Monster Cards. Once changed, the monster must remain in this position for the rest of the turn. |
| 1014 | 1482 | Bazoo the Soul-Eater | EARTH | Beast | 1600 | 900 | Effect | - | - | You can remove up to 3 cards in your Graveyard from play to increase the ATK of this monster by 300 points for each card removed from play until the end of your opponent's next turn. This effect can only be used once during your turn. |
| 895 | 139D | Birdface | WIND | Winged Beast | 1600 | 1600 | Effect | - | - | When this card is sent to the Graveyard as a result of battle, you may transfer one "Harpie Lady" from your Deck to your hand. |
| 94 | 1005 | Crass Clown | DARK | Fiend | 1600 | 1400 | Effect | stats, was 1350/1400 | - | When this card is changed from Defense Position to Attack Position, return 1 monster on your opponent's side of the field to the owner's hand. |
| 979 | 144C | Crimson Sentry | FIRE | Warrior | 1600 | 1200 | Effect | stats, was 1500/1200 | - | Offer this face-up card as a Tribute to return 1 of your monsters destroyed in battle during this turn to the bottom of your Deck. |
| 1098 | 1531 | Dark Scorpion Burglars | DARK | Warrior | 1600 | 1000 | Effect | stats, was 1000/1000 | - | When this card causes Battle Damage to your opponent's Life Points, your opponent must select one Spell Card from their Deck and send it to the Graveyard. Their Deck should then be shuffled. |
| 503 | 11AD | Fire Kraken | FIRE | Aqua | 1600 | 1500 | Normal | - | - |  |
| 1019 | 1487 | Garuda the Wind Spirit | WIND | Winged Beast | 1600 | 1200 | Effect | - | - | This monster can only be Special Summoned by removing 1 WIND monster in your Graveyard from play. As long as this monster remains face-up on the field, you may change the battle position of 1 of your opponent's face-up Monster Cards at each End Phase of your opponent's turn. |
| 1120 | 1588 | Gravekeeper's Spear Soldier | DARK | Spellcaster | 1600 | 1000 | Effect | stats, was 1500/1000 | - | When this card attacks with an ATK that is higher than the DEF of your opponent's Defense Position monster, the difference is caused as Battle Damage to your opponent's Life Points. |
| 780 | 1314 | Guardian of the Last Light | LIGHT | Fairy | 1600 | 2000 | Effect | NEW CARD (slot of Sorcerer of the Doomed) | - | If another monster you control is destroyed and sent to the Graveyard by an opponent's card effect, gain 1000 Life Points. |
| 1117 | 1584 | Inpachi | EARTH | Machine | 1600 | 1900 | Normal | - | Umbra & Lumis x1 |  |
| 981 | 144E | Lady Assailant of Flames | FIRE | Pyro | 1600 | 1000 | Effect | stats, was 1500/1000 | - | FLIP: Remove 3 cards from the top of your Deck from play to inflict 800 points of Direct Damage to your opponent's Life Points. |
| 976 | 1449 | Lady Panther | EARTH | Beast-Warrior | 1600 | 1300 | Effect | stats, was 1400/1300 | - | Offer this face-up card as a Tribute to return 1 of your monsters destroyed in battle during this turn to the top of your Deck. |
| 479 | 1193 | Maha Vailo | LIGHT | Spellcaster | 1600 | 1400 | Effect | stats, was 1550/1400 | Ryou x3 | In addition to the effects of Equip Cards, the ATK of this monster is increased by 500 points for each card equipped to this monster. |
| 872 | 1376 | Overdrive | EARTH | Machine | 1600 | 1500 | Normal | - | Bandit x2 |  |
| 900 | 13A3 | Robotic Knight | FIRE | Machine | 1600 | 1800 | Normal | - | Umbra & Lumis x1 |  |
| 1090 | 1527 | Royal Keeper | EARTH | Zombie | 1600 | 1700 | Effect | - | - | You can flip this card into face-down Defense Position once per turn during your Main Phase. After this card has been flipped face-up, its ATK and DEF are increased by 300 points until the end of the relevant turn. |
| 922 | 13E2 | Shining Abyss | LIGHT | Fairy | 1600 | 1800 | Normal | - | - |  |
| 1022 | 148B | Supply | EARTH | Warrior | 1600 | 800 | Effect | stats, was 1300/800 | - | FLIP: Return 2 Fusion-Material monsters that were sent to the Graveyard as a result of a Fusion Summon to your hand. |
| 567 | 11ED | Weather Report | WATER | Aqua | 1600 | 1500 | Effect | stats, was 950/1500 | - | FLIP: Destroys all opponent's face-up "Swords of Revealing Light" on the field. If "Swords of Revealing Light" is destroyed, you can perform your Battle Phase twice this turn (or your next turn, if activated during opponent's turn). |
| 987 | 1454 | Cure Mermaid | WATER | Fish | 1500 | 800 | Effect | - | Ishizu x2 | As long as this card remains face-up on your side of the field, increase your Life Points by 800 points during each of your Standby Phases. |
| 165 | 104E | Darkfire Dragon | DARK | Dragon | 1500 | 1250 | Fusion | - | - | "Firegrass" + "Petit Dragon" |
| 721 | 12B8 | Gamma The Magnet Warrior | EARTH | Rock | 1500 | 1800 | Normal | - | - |  |
| 43 | 0FD1 | Karbonala Warrior | EARTH | Warrior | 1500 | 1200 | Fusion | - | - | "M-Warrior #1" + "M-Warrior #2" |
| 55 | 0FDD | Moss Golem | EARTH | Rock | 1500 | 2000 | Normal | NEW CARD (slot of Giant Flea) | - |  |
| 914 | 13C7 | Revival Jam | WATER | Aqua | 1500 | 500 | Effect | - | - | When this card is sent to the Graveyard as a result of battle, you can Special Summon this card in face-up Defense Position at your next Standby Phase by paying 1000 Life Points. This must be declared when the monster is destroyed. You cannot change its position during the same turn it is Special Summoned in this way. |
| 1001 | 1465 | Headless Knight | EARTH | Fiend | 1450 | 1700 | Normal | - | - |  |
| 696 | 1288 | Alpha The Magnet Warrior | EARTH | Rock | 1400 | 1700 | Normal | - | - |  |
| 496 | 11A6 | Cannon Soldier | DARK | Machine | 1400 | 1300 | Effect | - | Arkana x2 | Offer 1 monster on your side of the field as a Tribute to inflict 500 points of Direct Damage to your opponent's Life Points. Monsters used for a Tribute Summon or that are offered as Tributes due to other cards' effects are excluded. |
| 1099 | 1532 | Don Zaloog | DARK | Warrior | 1400 | 1500 | Effect | - | - | When this card causes Battle Damage to your opponent's Life Points, you can activate one of the following effects:?Select one card from your opponent's hand at random and send it to the Graveyard.?Send two cards from the top of your opponent's Deck to the Graveyard. |
| 821 | 133F | Flying Kamakiri #1 | WIND | Insect | 1400 | 900 | Effect | search limit 1500 -> 1700 | - | When this card is sent to the Graveyard as a result of battle, you may select 1 WIND monster with an ATK of 1700 or less from your Deck and Special Summon it to the field in face-up Attack Position (no Tribute is required for monsters of Level 5 or more). The Deck is then shuffled. |
| 809 | 1333 | Giant Rat | EARTH | Beast | 1400 | 1450 | Effect | search limit 1500 -> 1700 | - | When this card is sent to the Graveyard as a result of battle, you may select 1 EARTH monster with an ATK of 1700 or less from your Deck and Special Summon it to the field in face-up Attack Position (no Tribute is required for monsters of Level 5 or more). The Deck is then shuffled. |
| 820 | 133E | Mother Grizzly | WATER | Beast-Warrior | 1400 | 1000 | Effect | search limit 1500 -> 1700 | - | When this card is sent to the Graveyard as a result of battle, you may select 1 WATER monster with an ATK of 1700 or less from your Deck and Special Summon it to the field in face-up Attack Position (no Tribute is required for monsters of Level 5 or more). The Deck is then shuffled. |
| 824 | 1342 | Mystic Tomato | DARK | Plant | 1400 | 1100 | Effect | search limit 1500 -> 1700 | Trusdale x2, Rare Hunter x1, Simon x2 | When this card is sent to the Graveyard as a result of battle, you may select 1 DARK monster with an ATK of 1700 or less from your Deck and Special Summon it to the field in face-up Attack Position (no Tribute is required for monsters of Level 5 or more). The Deck is then shuffled. |
| 871 | 1375 | Oni Tank T-34 | EARTH | Machine | 1400 | 1700 | Normal | - | Bandit x2 |  |
| 810 | 1334 | Senju of the Thousand Hands | LIGHT | Fairy | 1400 | 1000 | Effect | - | - | When this card is summoned to the field (excluding Special Summon), you may move 1 Ritual Monster Card from your Deck to your hand. The Deck is then shuffled. |
| 818 | 133C | Shining Angel | LIGHT | Fairy | 1400 | 800 | Effect | search limit 1500 -> 1700 | - | When this card is sent to the Graveyard as a result of battle, you can select 1 LIGHT monster with an ATK of 1700 or less from your Deck and Special Summon it to the field in face-up Attack Position (no Tribute is required for monsters of Level 5 or more). The Deck is then shuffled. |
| 823 | 1341 | Sonic Bird | WIND | Winged Beast | 1400 | 1000 | Effect | - | - | When this card is summoned (excluding Special Summon), you may move 1 Ritual Spell Card from your Deck to your hand. The Deck is then shuffled. |
| 688 | 127E | Toon Mermaid | WATER | Aqua | 1400 | 1500 | Effect | - | Maximillion x3 | This card cannot be summoned unless "Toon World" is on the field. This card cannot attack in the same turn that it is summoned. Pay 500 Life Points each time this monster attacks. When "Toon World" is destroyed, this card is also destroyed. If your opponent doesn't control a Toon monster on the field, this card may inflict Direct Damage to your opponent's Life Points. If a Toon monster is on your opponent's side of the field, your attacks must target the Toon monster. |
| 811 | 1335 | UFO Turtle | FIRE | Machine | 1400 | 1200 | Effect | search limit 1500 -> 1700 | - | When this card is sent to the Graveyard as a result of battle, you may select 1 FIRE monster with an ATK of 1700 or less from your Deck and Special Summon it to the field in face-up Attack Position (no Tribute is required for monsters of Level 5 or more). The Deck is then shuffled. |
| 625 | 1227 | Invader of the Throne | EARTH | Warrior | 1350 | 1700 | Effect | - | - | FLIP: Select 1 opponent's monster and switch control of it with this card. This effect cannot be activated during the Battle Phase. |
| 980 | 144D | Fire Princess | FIRE | Pyro | 1300 | 1500 | Effect | - | Tea x1, Ishizu x3 | Inflict 500 points of Direct Damage to your opponent's Life Points each time you increase your own Life Points. |
| 113 | 1019 | Kamionwizard | DARK | Spellcaster | 1300 | 1100 | Fusion | - | - | Mystical Elf + Curtain of the Dark Ones |
| 77 | 0FF3 | Lantern Jelly | WATER | Aqua | 1300 | 1900 | Normal | NEW CARD (slot of Grappler) | - |  |
| 1059 | 14D8 | The Dragon dwelling in the Cave | WIND | Dragon | 1300 | 2000 | Normal | - | Mako x1 |  |
| 1000 | 1464 | The Gross Ghost of Fled Dreams | DARK | Fiend | 1300 | 1800 | Normal | - | Mako x1 |  |
| 209 | 107B | Aqua Madoor | WATER | Spellcaster | 1200 | 2000 | Normal | - | Bonz x1 |  |
| 1077 | 1506 | Fushi No Tori | FIRE | Winged Beast | 1200 | 0 | Effect | - | - | This card cannot be Special Summoned. It can be Normal Summoned, Flip Summoned or flipped face-up, and will return to its owner's hand during the End Phase of the relevant turn. If this card causes Battle Damage to your opponent's Life Points, your Life Points are increased by the same amount. |
| 107 | 1013 | Goddess with the Third Eye | LIGHT | Fairy | 1200 | 1000 | Effect | - | - | You can substitute this card for any 1 Fusion-Material Monster. You cannot substitute for any other Fusion-Material Monsters in the current Fusion. |
| 1112 | 156C | Newdoria | DARK | Fiend | 1200 | 800 | Effect | - | - | When this card is sent to the Graveyard as a result of battle, you may select a monster on the field and destroy it. |
| 1096 | 152F | Pyramid Turtle | EARTH | Zombie | 1200 | 1400 | Effect | - | - | When this card is sent to the Graveyard as a result of battle, you may select one Zombie-Type monster with a DEF of 2000 or less from your Deck and Special Summon it to the field in face-up Attack or Defense Position (no Tribute is required for monsters of Level 5 or more). The Deck should then be shuffled. |
| 600 | 120E | Hourglass of Courage | LIGHT | Fairy | 1100 | 1200 | Effect | - | - | For 3 turns (including your opponent's) following the Summon of this card (including Flip Summon), the ATK and DEF of this monster is halved. After that, both ATK and DEF are doubled for the remainder of the Duel. |
| 965 | 141A | Island Turtle | WATER | Aqua | 1100 | 2000 | Normal | - | Weevil x1 |  |
| 1021 | 1489 | Tornado Bird | WIND | Winged Beast | 1100 | 1000 | Effect | - | - | FLIP: Return 2 Spell or Trap Cards on the field to the hands of their owner. |
| 558 | 11E4 | Witch of the Black Forest | DARK | Spellcaster | 1100 | 1200 | Effect | - | Trusdale x1, Yugi x1, Espa x1, Weevil x1, Bonz x2, Rare Hunter x3, Simon x3, Yami Bakura x2 | When this card is sent from the field to the Graveyard, move 1 monster with a DEF of 1500 or less from your Deck to your hand. Your Deck is then shuffled. |
| 252 | 10A8 | Beastking of the Swamps | WATER | Aqua | 1000 | 1100 | Effect | - | - | You can substitute this card for any 1 Fusion-Material Monster. You cannot substitute for any other Fusion-Material Monsters in the current Fusion. |
| 1052 | 14CB | Exiled Force | EARTH | Warrior | 1000 | 1000 | Effect | - | - | Offer this face-up card on your side of the field as a Tribute to destroy one monster on the field. If this card is used for a Tribute Summon or offered as a Tribute due to other cards' effects, its effect is not activated. |
| 982 | 144F | Fire Sorcerer | FIRE | Spellcaster | 1000 | 1500 | Effect | - | - | FLIP: Randomly select 2 cards from your hand and remove them from play to inflict 800 points of Direct Damage to your opponent's Life Points. |
| 1119 | 1587 | Gravekeeper's Guard | DARK | Spellcaster | 1000 | 1900 | Effect | - | - | Flip: Select a Monster Card on your opponent's side of the field (regardless of position) and return it to its owner's hand. |
| 896 | 139E | Kryuel | DARK | Fiend | 1000 | 1700 | Effect | - | - | When this card is sent to the Graveyard as a result of battle, toss a coin and call it. If you call it right, you can destroy one monster on your opponent's side of the field. |
| 1088 | 1525 | Poison Mummy | EARTH | Zombie | 1000 | 1800 | Effect | - | - | Flip: Causes 500 points of Direct Damage to your opponent's Life Points. |
| 405 | 1148 | Golgoil | EARTH | Machine | 900 | 1600 | Normal | - | Espa x1 |  |
| 216 | 1082 | Masked Sorcerer | DARK | Spellcaster | 900 | 1400 | Effect | - | Umbra & Lumis x2 | When you inflict damage to your opponent's Life Points with this card, draw 1 card from your Deck. |
| 144 | 1038 | Temple of Skulls | DARK | Zombie | 900 | 1300 | Normal | - | Espa x1 |  |
| 1050 | 14C5 | Throwstone Unit | EARTH | Warrior | 900 | 2000 | Effect | - | - | Offer one Warrior-Type monster on your side of the field as a Tribute to destroy one face-up monster on the field whose DEF is equal to or lower than the ATK of the Throwstone Unit. |
| 599 | 120D | Armored Starfish | WATER | Aqua | 850 | 1400 | Normal | - | Rex x1 |  |
| 403 | 1146 | Blocker | DARK | Machine | 850 | 1800 | Normal | - | Rex x1 |  |
| 990 | 1457 | The Forgiving Maiden | LIGHT | Fairy | 850 | 2000 | Effect | - | Tea x3 | Offer this face-up card as a Tribute to return 1 of your monsters destroyed in battle during this turn to your hand. |
| 915 | 13C9 | Flying Fish | WIND | Fish | 800 | 500 | Normal | - | Yugi x1, Mako x3 |  |
| 911 | 13C4 | Humanoid Slime | WATER | Aqua | 800 | 2000 | Normal | - | Rex x1, Strings x3 |  |
| 2 | 0FA8 | Mystical Elf | LIGHT | Spellcaster | 800 | 2000 | Normal | - | Rex x1 |  |
| 274 | 10BE | Protector of the Throne | EARTH | Warrior | 800 | 1500 | Normal | - | Rex x1 |  |
| 167 | 1050 | Spirit of the Harp | LIGHT | Fairy | 800 | 2000 | Normal | - | Rex x1 |  |
| 370 | 1123 | Toon Alligator | WATER | Reptile | 800 | 1600 | Normal | - | Rex x1 |  |
| 899 | 13A2 | Maiden of The Aqua | WATER | Aqua | 700 | 2000 | Effect | - | - | As long as this card remains face-up on the field, the field becomes "Umi" (however there is no increase/decrease of ATK/DEF due to the effects of "Umi". If there is an active Field Spell Card on the field, this effect is canceled. |
| 119 | 101F | Sleeping Lion | EARTH | Beast | 700 | 1700 | Normal | - | Yugi x1 |  |
| 1005 | 146A | Earthbound Spirit | EARTH | Fiend | 500 | 2000 | Normal | - | Tristan x1 |  |
| 250 | 10A5 | Prevent Rat | EARTH | Beast | 500 | 2000 | Normal | - | Tristan x1 |  |
| 706 | 129C | Big Shield Gardna | EARTH | Warrior | 100 | 2600 | Effect | - | - | When this card is face-down and targeted by a Spell Card whose effect targets only 1 monster the Spell Card is negated and this card is turned face-up in Defense Position. When this card is attacked, it is shifted to Attack Position following the Damage step. |

## Level 5 (103)

| Slot | ID | Name | Attribute | Type | ATK | DEF | Kind | Changed | Used by | Effect text |
|---|---|---|---|---|---|---|---|---|---|---|
| 720 | 12B6 | Cyber-Tech Alligator | WIND | Machine | 2500 | 2200 | Normal | stats, was 2500/1600 | Bandit x2, Seto x2, Duel x2 |  |
| 549 | 11DB | Man-eating Black Shark | WATER | Fish | 2400 | 2100 | Fusion | stats, was 2100/1300 | - | Sea Kamen + Gruesome Goo + Amazon of the Seas |
| 864 | 136E | Mr. Volcano | FIRE | Pyro | 2400 | 2100 | Normal | stats, was 2100/1300 | - |  |
| 623 | 1225 | Amphibious Bugroth | WATER | Aqua | 2350 | 2100 | Fusion | stats, was 1850/1300 | - | Ground Attacker Bugroth + Guardian of the Sea |
| 39 | 0FCD | Curse of Dragon | DARK | Dragon | 2350 | 2150 | Normal | stats, was 2000/1500 | - |  |
| 423 | 115B | Deepsea Shark | WATER | Fish | 2350 | 2200 | Fusion | stats, was 1900/1600 | - | "Bottom Dweller" + "Tongyo" |
| 861 | 136B | Flame Champion | FIRE | Pyro | 2350 | 2100 | Normal | stats, was 1900/1300 | - |  |
| 444 | 1170 | Kaminari Attack | WIND | Thunder | 2350 | 2150 | Fusion | stats, was 1900/1400 | - | "Ocubeam" + "Mega Thunderball" |
| 84 | 0FFB | King of Yamimakai | DARK | Fiend | 2350 | 2200 | Normal | stats, was 2000/1530 | - |  |
| 372 | 1125 | Parrot Dragon | WIND | Dragon | 2350 | 2100 | Normal | stats, was 2000/1300 | Shadi x1 |  |
| 468 | 1188 | Pragtical | EARTH | Dinosaur | 2350 | 2200 | Fusion | stats, was 1900/1500 | - | Trakadon + Flame Viper |
| 1007 | 146D | The Earl of Demise | DARK | Fiend | 2350 | 2100 | Normal | stats, was 2000/700 | - |  |
| 459 | 117F | Vermillion Sparrow | FIRE | Pyro | 2350 | 2200 | Fusion | stats, was 1900/1500 | - | Rhaimundos of the Red Sword + Fireyarou |
| 125 | 1025 | Ansatsu | EARTH | Warrior | 2300 | 2100 | Normal | stats, was 1700/1200 | - |  |
| 14 | 0FB4 | Battle Steer | EARTH | Beast-Warrior | 2300 | 2100 | Normal | stats, was 1800/1300 | Arkana x1 |  |
| 420 | 1158 | Beautiful Beast Trainer | EARTH | Warrior | 2300 | 2200 | Normal | stats, was 1750/1500 | - |  |
| 561 | 11E7 | Crow Goblin | WIND | Winged Beast | 2300 | 2200 | Normal | stats, was 1850/1600 | - |  |
| 492 | 11A2 | Cyber Saurus | EARTH | Machine | 2300 | 2150 | Fusion | stats, was 1800/1400 | - | "Blast Juggler" + "Two-Headed King Rex" |
| 566 | 11EC | Dark Witch | LIGHT | Fairy | 2300 | 2250 | Normal | stats, was 1800/1700 | - |  |
| 364 | 111D | Dungeon Worm | EARTH | Insect | 2300 | 2150 | Normal | stats, was 1800/1500 | - |  |
| 388 | 1136 | Emperor of the Land and Sea | WATER | Reptile | 2300 | 2150 | Normal | stats, was 1800/1500 | Umbra & Lumis x1 |  |
| 15 | 0FB5 | Flame Swordsman | FIRE | Warrior | 2300 | 2200 | Fusion | stats, was 1800/1600 | - | "Flame Manipulator" + "Masaki the Legendary Swordsman" |
| 68 | 0FEA | Garoozis | FIRE | Beast-Warrior | 2300 | 2150 | Normal | stats, was 1800/1500 | - |  |
| 378 | 112B | Giltia the D. Knight | LIGHT | Warrior | 2300 | 2200 | Fusion | stats, was 1850/1500 | - | "Guardian of the Labyrinth" + "Protector of the Throne" |
| 1113 | 1571 | Helpoemer | DARK | Fiend | 2300 | 2100 | Effect | stats, was 2000/1400 | - | When this card is sent to the Graveyard as a result of battle, its effect is activated. As long as this card exists in the Graveyard, your opponent must discard one card at random from their hand at the end of their Battle Phase. Neither player can Special Summon this card from the Graveyard. |
| 73 | 0FEF | Kairyu-Shin | WATER | Sea Serpent | 2300 | 2150 | Normal | stats, was 1800/1500 | - |  |
| 427 | 115F | Mech Bass | WATER | Machine | 2300 | 2150 | Normal | stats, was 1800/1500 | Umbra & Lumis x1 |  |
| 365 | 111E | Monster Tamer | EARTH | Warrior | 2300 | 2200 | Normal | stats, was 1800/1600 | Strings x1 |  |
| 124 | 1024 | Orion the Battle King | LIGHT | Fairy | 2300 | 2150 | Normal | stats, was 1800/1500 | - |  |
| 622 | 1224 | Queen of Autumn Leaves | EARTH | Plant | 2300 | 2150 | Normal | stats, was 1800/1500 | Strings x1 |  |
| 371 | 1124 | Rude Kaiser | EARTH | Beast-Warrior | 2300 | 2200 | Normal | stats, was 1800/1600 | Strings x1 |  |
| 715 | 12AA | Spikebot | DARK | Machine | 2300 | 2250 | Normal | stats, was 1800/1700 | - |  |
| 450 | 1176 | Wing Eagle | WIND | Winged Beast | 2300 | 2150 | Normal | stats, was 1800/1500 | - |  |
| 148 | 103C | Akihiron | WATER | Aqua | 2250 | 2150 | Normal | stats, was 1700/1400 | - |  |
| 885 | 138B | Alligator's Sword Dragon | WIND | Dragon | 2250 | 2200 | Fusion | stats, was 1700/1500 | Joey x1 | "Baby Dragon" + "Alligator's Sword" You can Inflict Direct Damage to your opponent's Life Points with this card if the only Attributes of Monster Cards on your opponent's side of the field are EARTH, WATER, or FIRE. |
| 122 | 1022 | Ancient Tool | DARK | Machine | 2250 | 2150 | Normal | stats, was 1700/1400 | Bandit x1 |  |
| 425 | 115D | Bottom Dweller | WATER | Fish | 2250 | 2250 | Normal | stats, was 1650/1700 | - |  |
| 93 | 1004 | Crawling Dragon | EARTH | Dragon | 2250 | 2150 | Normal | stats, was 1600/1400 | Bonz x1 |  |
| 86 | 0FFD | Dark Chimera | DARK | Fiend | 2250 | 2200 | Normal | stats, was 1610/1460 | Mai x1 |  |
| 410 | 114D | Dice Armadillo | EARTH | Machine | 2250 | 2300 | Normal | stats, was 1650/1800 | - |  |
| 109 | 1015 | Doma The Angel of Silence | DARK | Fairy | 2250 | 2150 | Normal | stats, was 1600/1400 | - |  |
| 1075 | 1502 | Great Long Nose | DARK | Beast-Warrior | 2250 | 2150 | Effect | stats, was 1900/1700 | - | This card cannot be Special Summoned. It can be Normal Summoned, Flip Summoned or flipped face-up, and will return to its owner's hand during the End Phase of the relevant turn. If this card causes Battle Damage to your opponent's Life Points, your opponent must skip their next Battle Phase. |
| 598 | 120C | Hunter Spider | EARTH | Insect | 2250 | 2150 | Normal | stats, was 1600/1400 | Mako x1 |  |
| 606 | 1214 | Ill Witch | LIGHT | Spellcaster | 2250 | 2200 | Normal | stats, was 1600/1500 | - |  |
| 391 | 1139 | Leogun | EARTH | Beast | 2250 | 2200 | Normal | stats, was 1750/1550 | - |  |
| 200 | 1072 | Mabarrel | DARK | Fiend | 2250 | 2150 | Normal | stats, was 1700/1400 | - |  |
| 632 | 122E | Machine Attacker | EARTH | Machine | 2250 | 2150 | Normal | stats, was 1600/1300 | Bonz x1 |  |
| 601 | 120F | Marine Beast | WATER | Fish | 2250 | 2200 | Fusion | stats, was 1700/1600 | - | Water Spellian + Behegon |
| 483 | 1198 | Morinphen | DARK | Fiend | 2250 | 2150 | Normal | stats, was 1550/1300 | - |  |
| 129 | 1029 | Octoberser | WATER | Aqua | 2250 | 2150 | Normal | stats, was 1600/1400 | Mako x1 |  |
| 477 | 1191 | Peacock | WIND | Winged Beast | 2250 | 2200 | Normal | stats, was 1700/1500 | - |  |
| 603 | 1211 | Rock Spirit | EARTH | Spellcaster | 2250 | 2350 | Normal | stats, was 1650/1900 | - |  |
| 434 | 1166 | Spike Seadra | WATER | Sea Serpent | 2250 | 2150 | Normal | stats, was 1600/1300 | - |  |
| 104 | 1010 | Spirit of the Winds | WIND | Spellcaster | 2250 | 2150 | Normal | stats, was 1700/1400 | Bandit x1 |  |
| 616 | 121E | Stone Ogre Grotto | EARTH | Rock | 2250 | 2200 | Normal | stats, was 1600/1500 | - |  |
| 605 | 1213 | Succubus Knight | DARK | Warrior | 2250 | 2150 | Normal | stats, was 1650/1300 | Mai x1 |  |
| 917 | 13CD | The Legendary Fisherman | WATER | Warrior | 2250 | 2150 | Effect | stats, was 1850/1600 | Mako x3 | When "Umi" is face-up on the field, this card is unaffected by any Spell Cards and cannot be attacked by your opponent's monsters. |
| 406 | 1149 | Clockwork Owl | LIGHT | Machine | 2200 | 1600 | Normal | NEW CARD (slot of Giganto) | - |  |
| 562 | 11E8 | Leo Wizard | EARTH | Spellcaster | 2200 | 2150 | Normal | stats, was 1350/1200 | Rex x1 |  |
| 992 | 1459 | Marie the Fallen One | DARK | Fiend | 2200 | 2100 | Effect | stats, was 1700/1200 | Tea x2, Ishizu x2 | As long as this card exists in your Graveyard, increase your Life Points by 200 points during each of your Standby Phases. |
| 424 | 115C | Metal Fish | WATER | Machine | 2200 | 2350 | Normal | stats, was 1600/1900 | Weevil x1 |  |
| 384 | 1132 | Ocubeam | LIGHT | Fairy | 2200 | 2250 | Normal | stats, was 1550/1650 | Rex x1, Espa x1 |  |
| 480 | 1194 | Rainbow Marine Mermaid | WATER | Fish | 2200 | 2250 | Normal | stats, was 1550/1700 | Espa x1 |  |
| 393 | 113B | Saber Slasher | DARK | Machine | 2200 | 2200 | Normal | stats, was 1450/1500 | Rex x1 |  |
| 12 | 0FB2 | Swamp Battleguard | EARTH | Warrior | 2200 | 2100 | Effect | stats, was 1800/1500 | - | Increase the ATK of this monster by 500 points for every face-up "Lava Battleguard" on your side of the field. |
| 512 | 11B6 | Togex | EARTH | Beast | 2200 | 2300 | Normal | stats, was 1600/1800 | Espa x1 |  |
| 346 | 110B | Yamadron | FIRE | Dragon | 2200 | 2300 | Normal | stats, was 1600/1800 | Espa x1 |  |
| 92 | 1003 | Zanki | EARTH | Warrior | 2200 | 2250 | Normal | stats, was 1500/1700 | Rex x1 |  |
| 85 | 0FFC | Barox | DARK | Fiend | 2150 | 2200 | Fusion | stats, was 1380/1530 | - | Frenzied Panda + Ryu-Kishin |
| 446 | 1172 | Bolt Escargot | WATER | Thunder | 2150 | 2200 | Normal | stats, was 1400/1500 | Tristan x1, Ryou x1 |  |
| 713 | 12A8 | Deepsea Warrior | WATER | Warrior | 2150 | 2200 | Effect | stats, was 1600/1800 | - | When "Umi" is face-up on the field, this card is unaffected by any Spell Cards. |
| 280 | 10C4 | Gatekeeper | DARK | Machine | 2150 | 2300 | Normal | stats, was 1500/1800 | Yugi x1 |  |
| 1093 | 152C | Giant Axe Mummy | EARTH | Zombie | 2150 | 2250 | Effect | stats, was 1700/2000 | - | You can flip this card into face-down Defense Position once per turn during your Main Phase. If the ATK of the monster attacking the Giant Axe Mummy when it is in face-down Defense Positon is lower than the Mummy's DEF, the attacking monster is destroyed. |
| 577 | 11F7 | Giant Turtle Who Feeds on Flames | WATER | Aqua | 2150 | 2300 | Normal | stats, was 1400/1800 | - |  |
| 52 | 0FDA | Hercules Beetle | EARTH | Insect | 2150 | 2350 | Normal | stats, was 1500/2000 | - |  |
| 344 | 1109 | Megasonic Eye | DARK | Machine | 2150 | 2300 | Normal | stats, was 1500/1800 | Yugi x1 |  |
| 526 | 11C4 | Misairuzame | WATER | Fish | 2150 | 2250 | Normal | stats, was 1400/1600 | Ryou x1 |  |
| 501 | 11AB | Sand Stone | EARTH | Rock | 2150 | 2250 | Normal | stats, was 1300/1600 | Tristan x1 |  |
| 357 | 1116 | Shadow Ghoul | DARK | Zombie | 2150 | 2100 | Effect | stats, was 1600/1300 | - | Increase the ATK of this monster by 100 points for each monster in your own Graveyard. |
| 541 | 11D3 | Steel Ogre Grotto #1 | EARTH | Machine | 2150 | 2300 | Normal | stats, was 1400/1800 | Trusdale x1 |  |
| 392 | 113A | Tatsunootoshigo | EARTH | Beast | 2150 | 2250 | Normal | stats, was 1350/1600 | Tristan x1, Ryou x1 |  |
| 621 | 1223 | Trent | EARTH | Plant | 2150 | 2300 | Normal | stats, was 1500/1800 | - |  |
| 617 | 121F | Winged Egg of New Life | LIGHT | Fairy | 2150 | 2250 | Normal | stats, was 1400/1700 | Ryou x1 |  |
| 435 | 1167 | 30,000-Year White Turtle | WATER | Aqua | 2100 | 2400 | Normal | stats, was 1250/2100 | Tristan x1 |  |
| 42 | 0FD0 | Illusionist Faceless Mage | DARK | Spellcaster | 2100 | 2400 | Normal | stats, was 1200/2200 | Tristan x1 |  |
| 697 | 128A | Invitation to a Dark Sleep | DARK | Spellcaster | 2100 | 2200 | Effect | stats, was 1500/1800 | - | When this monster is summoned (excluding Special Summon), select 1 of your opponent's monsters. As long as this card remains face-up on the field, the selected monster cannot attack. |
| 126 | 1026 | LaMoon | LIGHT | Spellcaster | 2100 | 2300 | Normal | stats, was 1200/1700 | - |  |
| 538 | 11D0 | Lava Battleguard | EARTH | Warrior | 2100 | 2200 | Effect | stats, was 1550/1800 | - | Increase the ATK of this card by 500 points for each face-up "Swamp Battleguard" on your side of the field. |
| 87 | 0FFE | Metal Guardian | DARK | Fiend | 2100 | 2400 | Normal | stats, was 1150/2150 | Tea x1 |  |
| 902 | 13A5 | Molten Behemoth | FIRE | Pyro | 2100 | 2350 | Normal | stats, was 1000/2200 | - |  |
| 454 | 117A | Queen Bird | WIND | Winged Beast | 2100 | 2350 | Normal | stats, was 1200/2000 | Tea x1 |  |
| 83 | 0FFA | Reaper of the Cards | DARK | Fiend | 2100 | 2300 | Effect | stats, was 1380/1930 | - | FLIP: Destroys 1 Trap Card on the field. If this card's target is face-down, flip it face-up. If the card is a Trap Card, it is destroyed. If not, it is returned to its face-down position. The flipped card is not activated. |
| 907 | 13AE | Shapesnatch | DARK | Machine | 2100 | 2300 | Normal | stats, was 1200/1700 | Tea x1 |  |
| 509 | 11B3 | Spirit of the Mountain | EARTH | Spellcaster | 2100 | 2300 | Normal | stats, was 1300/1800 | Tristan x1 |  |
| 897 | 139F | Airknight Parshath | LIGHT | Fairy | 1900 | 1400 | Effect | - | - | When attacking a monster belonging to your opponent that is in Defense Position, if the attacking card has an ATK higher than the DEF of your opponent's monster, the difference will be caused as Battle Damage to your opponent's Life Points. In this case, you may also draw one card from your Deck. |
| 95 | 1006 | Arcane Suppression | DARK | Spellcaster | 1900 | 1700 | Effect | NEW CARD (slot of Armored Zombie) | - | While this monster remains face-up on the field, your opponent cannot activate Spell Cards. |
| 1095 | 152E | Guardian Sphinx | EARTH | Rock | 1700 | 2400 | Effect | - | - | You can flip this card into face-down Defense Position once per turn during your Main Phase. When this card is Flip Summoned, all monsters on your opponent's side of the field are returned to the owner's hand. |
| 412 | 114F | Thunder Dragon | LIGHT | Thunder | 1600 | 1500 | Effect | - | - | Discard this card from your hand to the Graveyard to add up to 2 "Thunder Dragon" cards from your Deck to your hand. Your Deck is then shuffled. This effect is activated only during a Main Phase. |
| 88 | 0FFF | Catapult Turtle | WATER | Aqua | 1000 | 2000 | Effect | - | - | Offer 1 monster on your side of the field as a Tribute to inflict Direct Damage equal to half of the Tribute monster's ATK to your opponent's Life Points. Monsters used for a Tribute Summon or that are offered as Tributes due to other cards' effects are excluded. |
| 1043 | 14B4 | Byser Shock | DARK | Fiend | 800 | 600 | Effect | - | - | When this card is Normal Summoned, Flip Summoned, or Special Summoned,  all Set cards on the field are returned to their owner's hands. |
| 1125 | 1598 | Reaper on the Nightmare | DARK | Zombie | 800 | 600 | Fusion | - | - | "Spirit Reaper" + "Nightmare Horse"This monster can never be destroyed as a result of battle, although damage calculation is carried out normally. However, when this card is specifically designated as a target of the effect of a Spell, Trap, or Effect Monster Card, it is immediately destroyed. This monster can cause Direct Damage to your opponent's Life Points, even if there is a monster on your opponent's side of the field. When this card causes Battle Damage to your opponent's Life Points, your opponent must select a card at random from their hand and send it to the Graveyard. |
| 355 | 1114 | Labyrinth Wall | EARTH | Rock | 0 | 3000 | Normal | - | - |  |
| 351 | 1110 | Millennium Shield | EARTH | Warrior | 0 | 3000 | Normal | - | - |  |

## Level 6 (66)

| Slot | ID | Name | Attribute | Type | ATK | DEF | Kind | Changed | Used by | Effect text |
|---|---|---|---|---|---|---|---|---|---|---|
| 22 | 0FBC | Summoned Skull | DARK | Fiend | 2500 | 2150 | Normal | stats, was 2500/1200 | Yugi x2, Bonz x2, Joey x3, Maximillion x2, Umbra & Lumis x3, Strings x3, Odion x2, Marik Ishtar x2, Yami Bakura x2, Yami Yugi x2 |  |
| 689 | 127F | Toon Summoned Skull | DARK | Fiend | 2500 | 2100 | Effect | stats, was 2500/1200 | Maximillion x2 | This card cannot be summoned unless "Toon World" is on the field. This card cannot attack in the same turn that it is summoned. Pay 500 Life Points each time this monster attacks. When "Toon World" is destroyed, this card is also destroyed. If your opponent doesn't control a Toon monster on the field, this card may inflict Direct Damage to your opponent's Life Points. If a Toon monster is on your opponent's side of the field, your attacks must target the Toon monster. |
| 400 | 1143 | Void Serpent | DARK | Dragon | 2500 | 1400 | Normal | NEW CARD (slot of Cyber Soldier) | - |  |
| 1044 | 14B5 | Dark Ruler Ha Des | DARK | Fiend | 2450 | 1600 | Effect | - | - | As long as this card remains face-up on the field, the effects of any Effect Monsters destroyed by Fiend-Type monsters on your side of the field in battle are canceled. This card cannot be Special Summoned from the Graveyard. |
| 458 | 117E | Air Eater | WIND | Fiend | 2400 | 2200 | Normal | stats, was 2100/1600 | - |  |
| 916 | 13CA | Amphibian Beast | WATER | Fish | 2400 | 2300 | Normal | stats, was 2400/2000 | Mako x2 |  |
| 428 | 1160 | Aqua Dragon | WATER | Sea Serpent | 2400 | 2300 | Fusion | stats, was 2250/1900 | - | Fairy Dragon + Amazon of the Seas + Zone Eater |
| 555 | 11E1 | B. Dragon Jungle King | EARTH | Dragon | 2400 | 2300 | Normal | stats, was 2100/1800 | - |  |
| 493 | 11A3 | Bracchio-raidus | WATER | Dinosaur | 2400 | 2350 | Fusion | stats, was 2200/2000 | Rex x1 | Two-Headed King Rex + Crawling Dragon #2 |
| 453 | 1179 | Crimson Sunbird | FIRE | Winged Beast | 2400 | 2250 | Fusion | stats, was 2300/1800 | - | Faith Bird + Skull Red Bird |
| 556 | 11E2 | Empress Judge | EARTH | Warrior | 2400 | 2250 | Fusion | stats, was 2100/1700 | - | "Queen's Double" + "Hibikime" |
| 986 | 1453 | Empress Mantis | WIND | Insect | 2400 | 2150 | Normal | stats, was 2200/1400 | Weevil x2 |  |
| 898 | 13A0 | Fairy King Truesdale | WATER | Plant | 2400 | 2100 | Effect | stats, was 2200/1500 | - | As long as this card remains on your side of the field in face-up Defense Position, ATK and DEF of all of your face-up Plant-type monsters increase by 500 points. |
| 354 | 1113 | Fiend's Mirror | DARK | Fiend | 2400 | 2300 | Ritual | stats, was 2100/1800 | - | This monster is summoned with the Ritual Spell Card, "Beastly Mirror Ritual". You must also offer monsters whose total Level stars equal 6 or more as a Tribute from the field or your hand. |
| 677 | 1270 | Firewing Pegasus | FIRE | Beast | 2400 | 2250 | Normal | stats, was 2250/1800 | - |  |
| 513 | 11B7 | Flame Cerebrus | FIRE | Pyro | 2400 | 2300 | Normal | stats, was 2100/1800 | - |  |
| 469 | 1189 | Garvas | EARTH | Beast | 2400 | 2250 | Normal | stats, was 2000/1700 | - |  |
| 548 | 11DA | Great Mammoth of Goldfine | DARK | Zombie | 2400 | 2300 | Fusion | stats, was 2200/1800 | - | The Snake Hair + Dragon Zombie |
| 665 | 1264 | Hungry Burger | DARK | Warrior | 2400 | 2300 | Ritual | stats, was 2000/1850 | - | This monster can only be Ritual Summoned with the Ritual Spell Card, "Hamburger Recipe". You must also offer monsters whose total Level Stars equal 6 or more as a Tribute from the field or your hand. |
| 702 | 1296 | Jinzo | DARK | Machine | 2400 | 1500 | Effect | - | Espa x1, Joey x1 | As long as this card remains face-up on the field, all Trap Cards cannot be activated. The effects of all face-up Trap Cards are also negated. |
| 33 | 0FC7 | Judge Man | EARTH | Warrior | 2400 | 2200 | Normal | stats, was 2200/1500 | - |  |
| 1068 | 14E5 | Luster Dragon | WIND | Dragon | 2400 | 2200 | Normal | stats, was 2400/1400 | - |  |
| 515 | 11B9 | Mystical Sand | EARTH | Rock | 2400 | 2250 | Fusion | stats, was 2100/1700 | - | Giant Soldier of Stone + Ancient Elf |
| 451 | 1177 | Punished Eagle | WIND | Winged Beast | 2400 | 2300 | Fusion | stats, was 2100/1800 | - | "Blue-Winged Crown" + "Niwatori" |
| 91 | 1002 | Rabid Horseman | EARTH | Beast-Warrior | 2400 | 2250 | Fusion | stats, was 2000/1700 | - | "Battle Ox" + "Mystic Horseman" |
| 219 | 1085 | Roaring Ocean Snake | WATER | Aqua | 2400 | 2300 | Fusion | stats, was 2100/1800 | - | "Mystic Lamp" + "Hyosube" |
| 578 | 11F8 | Rose Spectre of Dunn | DARK | Plant | 2400 | 2300 | Fusion | stats, was 2000/1800 | - | Feral Imp + Snakeyashi |
| 429 | 1161 | Sea King Dragon | WATER | Sea Serpent | 2400 | 2250 | Normal | stats, was 2000/1700 | - |  |
| 457 | 117D | Soul Hunter | DARK | Fiend | 2400 | 2300 | Fusion | stats, was 2200/1800 | - | Lord of the Lamp + Invader from Another Dimension |
| 367 | 1120 | Swordstalker | DARK | Warrior | 2400 | 2250 | Normal | stats, was 2000/1600 | - |  |
| 862 | 136C | Twin-Headed Fire Dragon | FIRE | Pyro | 2400 | 2250 | Normal | stats, was 2200/1700 | - |  |
| 389 | 1137 | Ushi Oni | DARK | Fiend | 2400 | 2350 | Normal | stats, was 2150/1950 | - |  |
| 1089 | 1526 | Dark Dust Spirit | EARTH | Zombie | 2350 | 2200 | Effect | stats, was 2200/1800 | - | This card cannot be Special Summoned. It can be Normal Summoned, Flip Summoned or flipped face-up, and will return to the owner's hand during the End Phase of the relevant turn. When this card is Normal Summoned, Flip Summoned or flipped face-up, all other face-up monsters on the field are destroyed. |
| 681 | 1275 | Dokurorider | DARK | Zombie | 2350 | 2350 | Ritual | stats, was 1900/1850 | - | This monster can only be Ritual Summoned with the Ritual Spell Card, "Revival of Dokurorider". You must also offer monsters whose total Level Stars equal 6 or more as a Tribute from the field or your hand. |
| 517 | 11BB | Kwagar Hercules | EARTH | Insect | 2350 | 2250 | Fusion | stats, was 1900/1700 | - | "Kuwagata Alpha" + "Hercules Beetle" |
| 395 | 113D | Machine King | EARTH | Machine | 2350 | 2250 | Effect | stats, was 2200/2000 | - | Increase the ATK of this card by 100 points for each face-up Machine-Type monster on the field. |
| 397 | 113F | Metal Dragon | WIND | Machine | 2350 | 2300 | Fusion | stats, was 1850/1700 | - | "Steel Ogre Grotto #1" + "Lesser Dragon" |
| 439 | 116B | Millennium Golem | EARTH | Rock | 2350 | 2400 | Normal | stats, was 2000/2200 | - |  |
| 506 | 11B0 | Monstrous Bird | WIND | Winged Beast | 2350 | 2350 | Normal | stats, was 2000/1900 | - |  |
| 611 | 1219 | Nekogal #2 | EARTH | Beast-Warrior | 2350 | 2350 | Normal | stats, was 1900/2000 | - |  |
| 664 | 1263 | Performance of Sword | EARTH | Warrior | 2350 | 2300 | Ritual | stats, was 1950/1850 | - | This monster can only be Ritual Summoned with the Ritual Spell Card, "Commencement Dance". You must also offer monsters whose total Level Stars equal 6 or more as a Tribute from the field or your hand. |
| 505 | 11AF | Skullbird | WIND | Winged Beast | 2350 | 2250 | Fusion | stats, was 1900/1700 | - | Takuhee + Temple of Skulls |
| 411 | 114E | Sky Dragon | WIND | Dragon | 2350 | 2300 | Normal | stats, was 1900/1800 | - |  |
| 704 | 1299 | The Fiend Megacyber | DARK | Warrior | 2350 | 2100 | Effect | stats, was 2200/1200 | - | If your opponent has 2 or more monsters than you have on the field, you can summon this card without offering any Tributes. |
| 504 | 11AE | Turtle Bird | WATER | Aqua | 2350 | 2250 | Normal | stats, was 1900/1700 | - |  |
| 602 | 1210 | Warrior of Tradition | EARTH | Warrior | 2350 | 2250 | Fusion | stats, was 1900/1700 | - | "Sonic Maid" + "Beautiful Headhuntress" |
| 559 | 11E5 | Ancient One of the Deep Forest | EARTH | Beast | 2300 | 2350 | Normal | stats, was 1800/1900 | - |  |
| 707 | 129E | Dark Magician Girl | DARK | Spellcaster | 2300 | 2200 | Effect | stats, was 2000/1700 | Yami Yugi x3 | This card's ATK increases by 300 points for every "Dark Spellian" or "Spellian of Black Chaos" in either player's Graveyard. |
| 924 | 13E4 | Gadget Soldier | FIRE | Machine | 2300 | 2400 | Normal | stats, was 1800/2000 | - |  |
| 396 | 113E | Giant Mech-Soldier | EARTH | Machine | 2300 | 2350 | Normal | stats, was 1750/1900 | Arkana x1 |  |
| 89 | 1000 | Gyakutenno Megami | LIGHT | Fairy | 2300 | 2400 | Normal | stats, was 1800/2000 | Ishizu x1 |  |
| 79 | 0FF5 | Megazowler | EARTH | Dinosaur | 2300 | 2400 | Normal | stats, was 1800/2000 | Rex x1 |  |
| 675 | 126E | Meteor Dragon | EARTH | Dragon | 2300 | 2400 | Normal | stats, was 1800/2000 | - |  |
| 510 | 11B4 | Neck Hunter | DARK | Fiend | 2300 | 2350 | Normal | stats, was 1750/1900 | Arkana x1 |  |
| 377 | 112A | Pendulum Machine | DARK | Machine | 2300 | 2400 | Normal | stats, was 1750/2000 | Bandit x2, Strings x1 |  |
| 629 | 122B | Royal Guard | EARTH | Machine | 2300 | 2400 | Normal | stats, was 1900/2200 | - |  |
| 1015 | 1483 | Soul of Purity and Light | LIGHT | Fairy | 2300 | 2200 | Effect | stats, was 2000/1800 | - | This card can only be Special Summoned by removing 2 LIGHT monsters in your Graveyard from play. As long as this card remains face-up on the field, decrease the ATK of all monsters on your opponent's side of the field by 300 points during his/her Battle Phase. |
| 694 | 1285 | Steel Ogre Grotto #2 | EARTH | Machine | 2300 | 2400 | Normal | stats, was 1900/2200 | - |  |
| 11 | 0FB1 | Sword Arm of Dragon | EARTH | Dinosaur | 2300 | 2400 | Normal | stats, was 1750/2030 | Rex x1 |  |
| 923 | 13E3 | Beast of Gilfer | DARK | Fiend | 2250 | 2500 | Effect | stats, was 2200/2500 | - | When this card is sent to the Graveyard, it can be treated as an Equip Spell Card and can be used to equip 1 monster on the field. The ATK of a monster equipped with this card decreases by 500 points. |
| 485 | 119A | Dragon Seeker | DARK | Fiend | 2250 | 2300 | Effect | stats, was 2000/2100 | - | When this card is Summoned (excluding Special Summon), destroy 1 face-up Dragon-Type monster on the field. |
| 63 | 0FE5 | Harpie Lady Sisters | WIND | Winged Beast | 2250 | 2300 | Effect | stats, was 1950/2100 | Mai x3 | This monster can only be Special Summoned with the Spell Card "Elegant Egotist". |
| 529 | 11C7 | Skelgon | DARK | Zombie | 2250 | 2350 | Fusion | stats, was 1700/1900 | - | The Snake Hair + Blackland Fire Dragon |
| 539 | 11D1 | Tyhone #2 | FIRE | Dragon | 2250 | 2350 | Normal | stats, was 1700/1900 | - |  |
| 502 | 11AC | Boulder Tortoise | WATER | Aqua | 2150 | 2400 | Normal | stats, was 1450/2200 | - |  |
| 719 | 12B4 | Total Defense Shogun | DARK | Warrior | 2150 | 2500 | Effect | stats, was 1550/2500 | - | When this card is summoned (excluding Special Summon), it is placed on the field in Defense Position. This card can attack without being shifted to Attack Position. Damage results are calculated normally. |

## Level 7 (40)

| Slot | ID | Name | Attribute | Type | ATK | DEF | Kind | Changed | Used by | Effect text |
|---|---|---|---|---|---|---|---|---|---|---|
| 991 | 1458 | St. Joan | LIGHT | Fairy | 2800 | 2000 | Fusion | - | Tea x2, Ishizu x1 | "The Forgiving Maiden" + "Marie the Fallen One" |
| 597 | 120B | Twin-Headed Thunder Dragon | LIGHT | Thunder | 2800 | 2100 | Fusion | - | - | "Thunder Dragon" + "Thunder Dragon" |
| 966 | 141B | Wingweaver | LIGHT | Fairy | 2750 | 2400 | Normal | - | - |  |
| 670 | 1269 | Skull Knight | DARK | Spellcaster | 2650 | 2250 | Fusion | - | - | "Tainted Wisdom" + "Ancient Brain" |
| 698 | 128D | Barrel Dragon | DARK | Machine | 2600 | 2200 | Effect | - | Bandit x3, Seto x2 | Toss a coin 3 times. If 2 out of 3 results are Heads, destroy 1 monster on your opponent's side of the field. This card's effect can only be used during your own turn, once per turn. |
| 873 | 1377 | Buster Blader | EARTH | Warrior | 2600 | 2300 | Effect | - | - | The ATK of this card increases by 500 points for every Dragon-Type monster on your opponent's side of the field and Graveyard. |
| 37 | 0FCB | Gaia the Dragon Champion | WIND | Dragon | 2600 | 2100 | Fusion | - | - | "Gaia The Fierce Knight" + "Curse of Dragon" |
| 360 | 1119 | Sanga of the Thunder | LIGHT | Thunder | 2600 | 2200 | Effect | - | - | Reduce the ATK of an opponent's monster attacking this card to 0. This effect can be used only once. The card's owner chooses when to activate this effect. |
| 347 | 110C | Seiyaryu | LIGHT | Dragon | 2600 | 2300 | Normal | stats, was 2500/2300 | Umbra & Lumis x1, Strings x1 |  |
| 1074 | 1501 | Yamata Dragon | FIRE | Dragon | 2600 | 3100 | Effect | - | - | This card cannot be Special Summoned. It can be Normal Summoned, Flip Summoned or flipped face-up, and will return to its owner's hand during the End Phase of the relevant turn. If this card causes Battle Damage on your opponent's Life Points, you may draw cards from your Deck until you have five cards in your hand. |
| 380 | 112D | Zoa | DARK | Fiend | 2600 | 1900 | Normal | - | Bandit x1, Strings x1 |  |
| 678 | 1272 | Garma Sword | DARK | Warrior | 2550 | 2150 | Ritual | - | - | This monster is summoned with the Ritual Spell Card, "Garma Sword Oath". You must also offer monsters whose total Level stars equal 7 or more as a Tribute from the field or your hand. |
| 35 | 0FC9 | Dark Magician | DARK | Spellcaster | 2500 | 2100 | Normal | - | Yami Yugi x3 |  |
| 974 | 142D | Dark Magician | DARK | Spellcaster | 2500 | 2100 | Normal | - | Arkana x3 |  |
| 680 | 1274 | Fortress Whale | WATER | Fish | 2500 | 2150 | Ritual | stats, was 2350/2150 | - | This monster is summoned with the Ritual Spell Card, "Fortress Whale's Oath". You must also offer monsters whose total Level stars equal 7 or more as a Tribute from the field or your hand. |
| 718 | 12B3 | Garnecia Elefantis | EARTH | Beast-Warrior | 2500 | 2000 | Normal | stats, was 2400/2000 | - |  |
| 362 | 111B | Suijin | WATER | Aqua | 2500 | 2400 | Effect | - | - | Reduce the ATK of an opponent's monster attacking this card to 0. This effect can be used only once. The card's owner chooses when to activate this effect. |
| 345 | 110A | Super War-Lion | EARTH | Beast | 2500 | 2100 | Ritual | stats, was 2300/2100 | - | This monster is summoned with the Ritual Spell Card, "War-Lion Ritual". You must also offer monsters whose total Level stars equal 7 or more from the field or your hand as a Tribute. |
| 672 | 126B | Chakra | DARK | Fiend | 2450 | 2000 | Ritual | - | - | This monster is summoned with the Ritual Spell Card, "Resurrection of Chakra". You must also offer monsters whose total Level stars equal 7 or more as a Tribute from the field or your hand. |
| 711 | 12A6 | Sword Hunter | EARTH | Warrior | 2450 | 1700 | Effect | - | - | A monster destroyed by this card becomes an Equip Spell Card. Equip "Sword Hunter" with the card to increase the ATK of this monster by 200 points. The equipped card remains on the field until this card is destroyed. |
| 374 | 1127 | Bickuribox | DARK | Fiend | 2400 | 2000 | Fusion | stats, was 2300/2000 | - | "Crass Clown" + "Dream Clown" |
| 38 | 0FCC | Gaia The Fierce Knight | EARTH | Warrior | 2400 | 2100 | Normal | stats, was 2300/2100 | Mai x1, Bandit x1 |  |
| 375 | 1128 | Harpie's Pet Dragon | WIND | Dragon | 2400 | 2500 | Effect | stats, was 2000/2500 | Mai x2 | Increases the ATK and DEF of this card by 300 points for each face-up "Harpie Lady" on the field. |
| 913 | 13C6 | Humanoid Worm Drake | WATER | Aqua | 2400 | 2000 | Fusion | stats, was 2200/2000 | - | "Worm Drake" + "Humanoid Slime" |
| 414 | 1151 | Kaiser Dragon | LIGHT | Dragon | 2400 | 2000 | Fusion | stats, was 2300/2000 | - | Winged Dragon, Guardian of the Fortress #1 + Fairy Dragon |
| 361 | 111A | Kazejin | WIND | Spellcaster | 2400 | 2200 | Effect | - | - | Reduce the ATK of an opponent's monster attacking this card to 0. This effect can be used only once. The card's owner chooses when to activate this effect. |
| 359 | 1118 | Labyrinth Tank | DARK | Machine | 2400 | 2400 | Fusion | - | - | "Giga-Tech Wolf" + "Cannon Soldier" |
| 379 | 112C | Launcher Spider | FIRE | Machine | 2400 | 2500 | Normal | stats, was 2200/2500 | Rex x1, Espa x1, Bandit x1 |  |
| 674 | 126D | Mikazukinoyaiba | DARK | Dragon | 2400 | 2350 | Normal | stats, was 2200/2350 | Tristan x1, Ryou x1, Yugi x1, Rex x1 |  |
| 82 | 0FF8 | Red-Eyes B. Dragon | DARK | Dragon | 2400 | 2000 | Normal | - | Joey x1 |  |
| 686 | 127C | Ryu-Ran | FIRE | Dragon | 2400 | 2600 | Normal | stats, was 2200/2600 | Espa x1, Bonz x1, Mako x1 |  |
| 669 | 1268 | Serpent Night Dragon | DARK | Dragon | 2400 | 2400 | Normal | stats, was 2350/2400 | Arkana x1 |  |
| 667 | 1266 | Skull Guardian | LIGHT | Warrior | 2400 | 2500 | Ritual | stats, was 2050/2500 | - | This monster can only be Ritual Summoned with the Ritual Spell Card, "Novox's Prayer". You must also offer monsters whose total Level Stars equal 7 or more as a Tribute from the field or your hand. |
| 684 | 1279 | Slot Machine | DARK | Machine | 2400 | 2300 | Normal | stats, was 2000/2300 | Bandit x1 |  |
| 413 | 1150 | Stone D. | EARTH | Rock | 2400 | 2300 | Normal | stats, was 2000/2300 | Tea x1, Tristan x1 |  |
| 69 | 0FEB | Thousand Dragon | WIND | Dragon | 2400 | 2000 | Fusion | - | - | "Time Wizard" + "Baby Dragon" |
| 716 | 12B1 | The Last Warrior from Another Planet | EARTH | Warrior | 2350 | 2300 | Fusion | - | - | "Zombyra the Dark" + "Maryokutai" When this card is Special Summoned, destroy all monsters on your side of the field except this card. As long as this card remains face-up on the field, both player cannot Summon (including Flip Summon or Special Summon) any monster. |
| 687 | 127D | Manga Ryu-Ran | FIRE | Dragon | 2200 | 2600 | Effect | - | - | This card cannot be summoned unless "Toon World" is on the field. This card cannot attack in the same turn that it is summoned. Pay 500 Life Points each time this monster attacks. When "Toon World" is destroyed, this card is also destroyed. If your opponent doesn't control a Toon monster on the field, this card may inflict Direct Damage to your opponent's Life Points. If a Toon monster is on your opponent's side of the field, your attacks must target the Toon monster. |
| 695 | 1287 | Hyozanryu | LIGHT | Dragon | 2100 | 2800 | Normal | - | Tristan x1, Ryou x1 |  |
| 358 | 1117 | Wall Shadow | DARK | Warrior | 1600 | 3000 | Effect | - | - | You cannot Normal Summon this monster. This card can only be Special Summoned by offering "Labyrinth Wall" equipped with "Spellal Labyrinth" as a Tribute. No other Tribute Monsters are necessary. |

## Level 8 (23)

| Slot | ID | Name | Attribute | Type | ATK | DEF | Kind | Changed | Used by | Effect text |
|---|---|---|---|---|---|---|---|---|---|---|
| 676 | 126F | Meteor B. Dragon | FIRE | Dragon | 3500 | 2000 | Fusion | - | - | Red-Eyes B. Dragon + Meteor Dragon |
| 67 | 0FE9 | Perfectly Ultimate Great Moth | EARTH | Insect | 3500 | 3000 | Effect | - | - | This monster can only be Special Summoned by offering "Petit Moth" as a Tribute on the 6th of your turns after "Petit Moth" has been equipped with "Cocoon of Evolution". |
| 884 | 138A | Valkyrion the Magna Warrior | EARTH | Rock | 3500 | 3850 | Effect | - | - | You may Special Summon this card by offering "Alpha The Magnet Warrior", "Beta The Magnet Warrior", and "Gamma The Magnet Warrior" from your hand or the field as a Tribute. If "Alpha The Magnet Warrior", "Beta The Magnet Warrior", and "Gamma The Magnet Warrior" are in the Graveyard, you can offer this card as a Tribute to Special Summon these 3 cards to the field. |
| 926 | 13E6 | The Masked Beast | DARK | Fiend | 3200 | 1800 | Ritual | - | Umbra & Lumis x1 | This monster can only be Ritual Summoned with the Ritual Spell Card, "Curse of the Masked Beast". You must also offer monsters whose total Level Stars equal 8 or more as a Tribute from the field or your hand. |
| 353 | 1112 | Black Luster Soldier | EARTH | Warrior | 3000 | 2500 | Ritual | - | - | This monster is summoned with the Ritual Spell Card, "Black Luster Ritual". You must also offer monsters whose total Level stars equal 8 or more from the field or your hand as a Tribute. |
| 710 | 12A5 | Blue-Eyes Toon Dragon | LIGHT | Dragon | 3000 | 2500 | Effect | - | Maximillion x1 | This card cannot be summoned unless "Toon World" is on the field. This card cannot attack in the same turn that it is summoned. Pay 500 Life Points each time this monster attacks. When "Toon World" is destroyed, this card is also destroyed. If your opponent doesn't control a Toon monster on the field, this card may inflict Direct Damage to your opponent's Life Points. If a Toon monster is on your opponent's side of the field, your attacks must target the Toon monster. |
| 1 | 0FA7 | Blue-Eyes White Dragon | LIGHT | Dragon | 3000 | 2500 | Normal | - | Trusdale x1, Seto x3, Duel x3 |  |
| 671 | 126A | Cosmo Queen | DARK | Spellcaster | 2900 | 2450 | Normal | - | - |  |
| 668 | 1267 | Tri-Horned Dragon | DARK | Dragon | 2850 | 2350 | Normal | - | - |  |
| 1076 | 1504 | Hino-Kagu-Tsuchi | FIRE | Pyro | 2800 | 2900 | Effect | - | - | This card cannot be Special Summoned. It can be Normal Summoned, Flip Summoned or flipped face-up, and will return to its owner's hand during the End Phase of the relevant turn. If this card causes Battle Damage on your opponent's Life Points, your opponent must discard all cards in their hand during the next Draw Phase before they draw. |
| 683 | 1278 | Magician of Black Chaos | DARK | Spellcaster | 2800 | 2600 | Ritual | - | Yami Yugi x3 | This monster is summoned with the Ritual Spell Card, "Dark Spell Ritual". You must also offer monsters whose total Level stars equal 8 or more from the field or your hand as a Tribute. |
| 349 | 110E | Zera The Mant | DARK | Fiend | 2800 | 2300 | Ritual | - | - | This monster is summoned with the Ritual Spell Card, "Zera Ritual". You must also offer monsters whose total Level stars equal 7 or more from the field or your hand as a Tribute. |
| 666 | 1265 | Sengenjin | EARTH | Beast-Warrior | 2750 | 2500 | Normal | - | - |  |
| 30 | 0FC4 | Abyssal Overlord | DARK | Fiend | 2700 | 2200 | Fusion + effect | NEW CARD (slot of Zombie Warrior) | - | Convergence Monster: 2 DARK monsters. Tribute them to Convergence Summon this card from your Fusion Deck. Gains 500 ATK for each other face-up DARK monster you control. When Convergence Summoned: add 1 DARK monster from your Graveyard to your hand. |
| 131 | 102B | Crimson Flame Emperor | FIRE | Warrior | 2600 | 2000 | Fusion + effect | NEW CARD (slot of Charubin the Fire Knight) | - | Convergence Monster: 2 FIRE monsters. Tribute them to Convergence Summon this card from your Fusion Deck. Gains 500 ATK for each other face-up FIRE monster you control. When Convergence Summoned: destroy 1 Spell or Trap Card on the field. |
| 57 | 0FDF | Great Moth | EARTH | Insect | 2600 | 2500 | Effect | - | - | This monster can only be Special Summoned by offering "Petit Moth" as a Tribute on the 4th of your turns after "Petit Moth" has been equipped with "Cocoon of Evolution". |
| 673 | 126C | Crab Turtle | WATER | Aqua | 2550 | 2500 | Ritual | - | - | This monster can only be Ritual Summoned with the Ritual Spell Card, "Turtle Oath". You must also offer monsters whose total Level Stars equal 8 or more as a Tribute from the field or your hand. |
| 473 | 118D | Ancient Verdant Dragon | EARTH | Dragon | 2500 | 2800 | Fusion + effect | NEW CARD (slot of Flower Wolf) | - | Convergence Monster: 2 EARTH monsters. Tribute them to Convergence Summon this card from your Fusion Deck. Gains 500 ATK for each other face-up EARTH monster you control. When Convergence Summoned: Special Summon 1 Level 4 or lower EARTH monster from your Deck. |
| 266 | 10B6 | Tempest Sky Sovereign | WIND | Winged Beast | 2500 | 2100 | Fusion + effect | NEW CARD (slot of Mavelus) | - | Convergence Monster: 2 WIND monsters. Tribute them to Convergence Summon this card from your Fusion Deck. Gains 500 ATK for each other face-up WIND monster you control. When Convergence Summoned: return 1 face-up card on the field to its owner's hand. |
| 679 | 1273 | Javelin Beetle | EARTH | Insect | 2450 | 2550 | Ritual | - | - | This monster is summoned with the Ritual Spell Card, "Javelin Beetle Pact". You must also offer monsters whose total Level stars equal 8 or more from the field or your hand as a Tribute. |
| 481 | 1195 | Celestial Radiance | LIGHT | Fairy | 2400 | 2600 | Fusion + effect | NEW CARD (slot of Musician King) | - | Convergence Monster: 2 LIGHT monsters. Tribute them to Convergence Summon this card from your Fusion Deck. Gains 500 ATK for each other face-up LIGHT monster you control. When Convergence Summoned: gain 500 Life Points for each face-up LIGHT monster you control. |
| 225 | 108C | Tidal Sovereign | WATER | Sea Serpent | 2400 | 2500 | Fusion + effect | NEW CARD (slot of Rare Fish) | - | Convergence Monster: 2 WATER monsters. Tribute them to Convergence Summon this card from your Fusion Deck. Gains 500 ATK for each other face-up WATER monster you control. When Convergence Summoned: add 1 WATER monster from your Graveyard to your hand. |
| 1002 | 1466 | Dark Necrofear | DARK | Fiend | 2200 | 2800 | Effect | - | - | This card can only be Special Summoned by removing 3 Fiend-Type monsters in your Graveyard from play. When this card is destroyed in battle or by your opponent's card effect, it is treated as an Equip Spell Card at the end of the turn. Equip 1 of your opponent's monsters with this card. As long as it is equipped with this card, you control the equipped monster. |

## Level 9 (2)

| Slot | ID | Name | Attribute | Type | ATK | DEF | Kind | Changed | Used by | Effect text |
|---|---|---|---|---|---|---|---|---|---|---|
| 213 | 107F | B. Skull Dragon | DARK | Dragon | 3200 | 2500 | Fusion | - | Joey x1 | "Summoned Skull" + "Red-Eyes B. Dragon" |
| 1008 | 146E | Dark Sage | DARK | Spellcaster | 2800 | 3200 | Effect | - | - | When you activate the effect of "Time Wizard" and call it right, you can summon this card from either your hand or your Deck by offering 1"Dark Spellian" as a Tribute. Then move 1 Spell Card from your Deck to your hand and shuffle your Deck. |

## Level 11 (1)

| Slot | ID | Name | Attribute | Type | ATK | DEF | Kind | Changed | Used by | Effect text |
|---|---|---|---|---|---|---|---|---|---|---|
| 363 | 111C | Gate Guardian | DARK | Warrior | 3750 | 3400 | Effect | - | - | This card can only be Special Summoned by offering "Sanga of the Thunder", "Kazejin" and "Suijin" on your side of the field as a Tribute. |

## Level 12 (1)

| Slot | ID | Name | Attribute | Type | ATK | DEF | Kind | Changed | Used by | Effect text |
|---|---|---|---|---|---|---|---|---|---|---|
| 369 | 1122 | Blue-Eyes Ultimate Dragon | LIGHT | Dragon | 4500 | 3800 | Fusion | - | Seto x2, Duel x2 | Blue-Eyes White Dragon + Blue-Eyes White Dragon + Blue-Eyes White Dragon |
