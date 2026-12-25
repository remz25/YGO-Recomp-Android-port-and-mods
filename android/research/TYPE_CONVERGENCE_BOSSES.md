# Type Convergence bosses: what was built

Status on 2026-12-25, version 0.17.0. Audit and decisions: [TYPE_CONVERGENCE_AUDIT.md](TYPE_CONVERGENCE_AUDIT.md).
Tribute 2 face-up monsters you control of one Type and Special Summon that Type's Level 10 boss from the Fusion Deck. Attribute, Level and ATK of the
Tributes do not matter. It uses the same one Convergence Summon a turn as the Sovereigns. Fusion Summons and the Sovereigns are unchanged.

## Cards, slots and IDs

ATK is 300 below the first design, as approved; DEF is the design's. The bosses take the place of Fusion Monsters (approved): whoever owns the old card owns the
boss. Their Polymerization recipes are gone.

| No. | Konami ID | Was | Boss | Type | Attribute | ATK / DEF |
|---|---|---|---|---|---|---|
| 85 | 0xFFC | Barox | Demon Lord of the Abyss | Fiend | DARK | 2900 / 2400 |
| 113 | 0x1019 | Kamionwizard | Archmage of the Eternal Circle | Spellcaster | DARK | 2700 / 2700 |
| 165 | 0x104E | Darkfire Dragon | Draconic World Emperor | Dragon | DARK | 3000 / 2800 |
| 185 | 0x1063 | Fusionist | King of the Primal Hunt | Beast | EARTH | 2600 / 2700 |
| 211 | 0x107D | Flame Ghost | Undying Emperor of the Dead | Zombie | DARK | 2800 / 3000 |
| 287 | 0x10CC | Dragoness the Wicked Knight | Supreme General, World Conqueror | Warrior | EARTH | 2900 / 2800 |
| 374 | 0x1127 | Bickuribox | War God, Feral Tyrant | Beast-Warrior | EARTH | 2800 / 2500 |
| 397 | 0x113F | Metal Dragon | Omega Machine Colossus | Machine | LIGHT | 3000 / 3000 |
| 423 | 0x115B | Deepsea Shark | Leviathan, Devourer of Seas | Fish | WATER | 2700 / 2900 |
| 444 | 0x1170 | Kaminari Attack | Raijin, Storm Sovereign | Thunder | LIGHT | 2800 / 2600 |
| 451 | 0x1177 | Punished Eagle | Heaven's Tempest Phoenix | Winged Beast | WIND | 2700 / 2600 |
| 457 | 0x117D | Soul Hunter | Seraphic Judgement Sovereign | Fairy | LIGHT | 2600 / 3000 |
| 459 | 0x117F | Vermillion Sparrow | Infernal Sun Dragon | Pyro | FIRE | 2800 / 2500 |
| 468 | 0x1188 | Pragtical | Extinction Dragon Tyrant | Dinosaur | EARTH | 2900 / 2600 |
| 505 | 0x11AF | Skullbird | Abyssal Leviathan Emperor | Sea Serpent | WATER | 3000 / 3000 |
| 515 | 0x11B9 | Mystical Sand | Titan of the Shattered World | Rock | EARTH | 2700 / 3500 |
| 517 | 0x11BB | Kwagar Hercules | Ultimate Hive Overlord | Insect | WIND | 2600 / 2800 |
| 529 | 0x11C7 | Skelgon | Serpent King, Ouroboros | Reptile | EARTH | 2700 / 2800 |
| 578 | 0x11F8 | Rose Spectre of Dunn | Worldroot, Eternal Overgrowth | Plant | EARTH | 2600 / 3200 |
| 601 | 0x120F | Marine Beast | Abyssal Worldbreaker | Aqua | WATER | 2700 / 2800 |

## How rules were read where the design leaves room

| Card | In the game |
|---|---|
| Heaven's Tempest Phoenix, "+500 ATK when it attacks" | +500 during your whole Battle Phase, the way the game's own Spirit of Flames works. In battle the result is the same. **For your approval** |
| "Up to 2" | choose one, then a second or stop (B on the field, No in a list). For cards on the field the first can be skipped with B too |
| Supreme General | can attack twice like Hayabusa Knight, also without a target the second time |
| War God, Worldroot | choose "Activate" on the card in your Main Phase; once per turn |
| Serpent King | counts monsters destroyed by battle and by card effects, up to 15 a turn |
| Demon Lord | damage only if the monster was really destroyed |
| Seraphic, Hive | their bonus ends as soon as they leave the field |
| Ultimate Hive, Undying Emperor | choose one after the other; only as many as there are free zones |

## Code

| File | What |
|---|---|
| `cards/bosses/bosses.c`, `game.s` | all twenty effects, at 0x08D80000. `cards/bosses/build.sh` builds `bosses.bin` |
| `cards/systems/convergence.s` | a material can be a Type (bit 7) instead of an Attribute; the message is now "These monsters do not match. Select again." |
| `cards/make_patch.py` | `effect = "type_boss"`, Types in `materials`, the places below |
| `cards/cards.toml`, `cards/art/` | the cards and their pictures |
| `cards/balance.toml` | the lines for 16 of the replaced Fusion Monsters are gone |

Places in the game's code (all checked before they are changed): 0x1C72C ATK, 0x2BFF0 destroyed by battle, 0x5ECE8 destroyed by an effect, shared with the
older cards; new: 0x2F9A8 result of a battle (Titan), 0x1D6CC new turn, 0x6523C and 0x636F0 second attack, 0x62224 the card's menu.

## Tests

Each boss was summoned in a running duel (the game itself in an emulator, buttons pressed, field set up beforehand), ATK read with the game's own routine.

| Test | Result |
|---|---|
| 20 bosses: summon, effect on summon, other effect | PASS, all 20 |
| Two monsters of different Types | PASS: "These monsters do not match", nothing is Tributed |
| No matching pair | PASS: no Convergence Summon offered |
| Second Convergence Summon in the turn | PASS: no longer offered |
| Field full with five monsters | PASS (two leave, boss and one more come) |
| Nothing to destroy, no monster in the Deck, one target only | PASS, effect just ends |
| War God, Worldroot: only once a turn; War God, Serpent King: bonus gone next turn | PASS |
| Supreme General: third attack refused | PASS |
| Titan against 3000 ATK: with and without another Rock | PASS, survives / is destroyed |
| Torrential Tribute answers the summon | PASS: boss gone, no effect, duel goes on |
| Bottomless Trap Hole, Solemn Judgment against a boss | NOT TESTED: the computer chose not to use them. The same summon code answers them with the Sovereigns |
| 8200 ATK in battle against 3000 | PASS, 5200 damage |
| B at the first choice; General's second attack direct | PASS |
| App save state in the middle of a choice | PASS, same result after loading |
| A boss on the computer's side | NOT TESTED; the computer never Convergence Summons |
| Phone | NOT TESTED |

Older features: `campaign_decks` 28 of 28, Championship decks 24, draw, league (4 tournaments), reward (5424 writes), computer choices and Deck Recipes PASS. Convergence
suite: 53 of 55 PASS. The other two (random play in the old test program) report the same on versions 0.13 and later: that program's keys get
stuck in the first choice, so they prove nothing. Random play in the newer program, three duels with bosses on both sides, about 22,000 frames each: no
crash, no freeze.

## Pictures that fill the card

`native/card_art.cpp`: on the field, in the hand and in the Graveyards the picture now covers 16x25 pixels instead of 14x15; one line of the card's colour stays as its
edge. "Card pictures" in the in-game menu switches back to the small ones. Up to 20 different cards fit; if there are more, or their edge colour cannot be had any more,
single cards use the small picture. Tried with all 22 zones and 6 cards in the hand taken: 27 of 28 shown full. Save state and switching: PASS.
