# Cards and capacity

## Tables [ROM]

The game uses a **card number** (1-1086) and a **card ID**. Numbers 1083-1086 are the four tokens.

| Table | ROM offset | Entry |
|---|---|---|
| number to ID | `0x833C80` | u16; 607 references in the code |
| ID to number | `0x8355FC` | u16, 2048 places, 108 references |
| stats | `0x832B84` | u32: DEF/10, ATK/10, kind, type, level, Attribute; 692 references |
| pictures | `0x3964E4` | 4320 bytes, 72x80, 6 bits a pixel |
| palettes | `0x810C04` | 64 colours |
| names, 6 languages | English lists at `0x385524` and `0x8365FC` | 64 bytes each |
| text offsets, 6 languages | `0x953AC0`, step `0x2000` | u32 |
| effects | `0x232BF4` | 425 records of 24 bytes: ID and five routines |
| copy limits | `0x23F6F4` | 50 records: ID, limit. Every other card: 3 |

IDs from `0x7D0` mean "second picture of the card with this ID minus `0x7D0`". New cards must not use them.
The tables lie directly behind each other: adding cards means moving the tables to free space and changing their references.

## Can 26 cards be *added*?

| Limit | State | |
|---|---|---|
| Card number | 11 bits, up to 2047 | enough [ROM] |
| Card trunk in the save | one u32 per number, `0x8` to `0x2008` = 2048 places | **enough** [ROM] |
| Free IDs below `0x600` | far more than 26 | enough [ROM] |
| ROM | 4.5 MB free at the end, from `0xBB422D`; 26 cards need under 0.2 MB | enough [ROM]. 32 MB is not needed |
| Loops over all cards | `0x43E` or `0x43F` as last card in 14 routines | to change, each on its own [ROM] |
| **Card list of the deck editor** | room for exactly 1087 entries (`0x0201DE64`); the deck's own list follows directly | **too small** for a player who owns nearly everything. Move the lists to free memory [ROM] |

Verdict: **add the cards, replace none.** Not proven until one added card works in all screens (Phase 5, but see the risks: this test should come early).

### Reserve list, only if adding fails

26 Normal Monsters that no opponent's deck and no counter-card list uses, without effect record, without their own ID in the code and in no Fusion text found. They
do appear in packs, so replacing them changes those packs. **Not needed as things stand, nothing is replaced.**

Kattapillar, Bone Mouse, Change Slime, Fungi of the Musk, Pot the Trick, Flame Viper, Psychic Kappa, Turu-Purun, White Dolphin,
Tentacle Plant, Korogashi, Wretched Ghost of the Attic, Flame Dancer, Zarigun, Ganigumo, Boo Koo, Frog The Jam, Serpent Marauder,
Wicked Mirror, Abyss Flower, Cyber Commander, Mechaleon, The Wandering Doomed, Dharma Cannon, Gorgon Egg, Lightning Conger.

## Memory

* EWRAM above `0x02020420` is not referenced and was empty in all five states looked at, except `0x02030000`, which 5 routines use as a work area [ROM, SEEN]. About 60 KB.
* Text: 8-bit letters for the European languages; names up to 63 letters fit the table, screens show less.
* Small card pictures in the duel are **black in the original too** [SEEN]. The 2004 solution could be carried over later (Phase 7).

## Every way to get a card

| Route | Where | Draws from | Convergence Monsters |
|---|---|---|---|
| Pack after a won duel | `0x75944`, screen `0x76BA8` | fixed list per pack | safe: not in any list |
| Weekly and special packs `0x65`-`0x69` | same | fixed lists | safe |
| Ghouls `0x68`, tournaments `0x6B`-`0x6D` | same | fixed lists | safe |
| **Pack `0x6E`** (beaten target) | same | **random from all numbers** | **must be blocked** |
| **Limitation test prize** | `0x9D9C` | **random from all cards not owned** of a kind (Warrior, Spellcaster, Dragon, Insect, low level, ...) | **must be blocked** |
| Password | `0x91364`, `0x9194C` | password table | give them no valid password |
| Trade by link cable | `0x92C4C` | the partner's cards | decision needed: block, or allow? |
| Starter deck, new game | `0xE3FC` | fixed lists | safe |
| Taken by a Ghoul and won back | `0x8E48`, `0x8B094` | list of rare cards | safe, not in the list |
| All cards at once | `0x8AB6C`, only from the developers' menu | all numbers | leave out |

The routine that puts a card in the trunk is `0x8AF18`; its callers are the complete list [ROM]. Packs were opened 400 times each in the CPU
emulator (32 pack types). No gift for completing the game was found among its callers.

### Which packs are open [ROM]

* 1-7 and 41: always. 11-14: when the player owns a certain card.
* 21, 22, 23, 24: from 500, 1000, 2000, 3000 points.
* 25: every duelist beaten once, a Saturday tournament, a Challenge Cup and a K.C. Cup won. 26: 10 wins against every duelist. 33, 34: 1 or 10 Saturday tournaments won. 35: 10 of the special packs open.
* 42: three wins in a row. `0x65`: Mondays, except every fourth. `0x66`, `0x67`: 500 and 1000 cards. `0x6E`: after beating a target.

Every fourth pack without a rare card improves the odds (counter in the save). Boss packs can be new pack types with their own list.
