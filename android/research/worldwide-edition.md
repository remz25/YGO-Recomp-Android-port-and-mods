# Our work in Worldwide Edition: what can be carried over

*Yu-Gi-Oh! Worldwide Edition - Stairway to the Destined Duel* (USA, AYWE, SHA-1 53d4ae06d1b605f8925c53d6c585478d73ff55c0). State: investigated, one card shown in a running duel. Nothing is built yet.

It is the same engine, compiled anew: 3 % of the routines are the same with their addresses masked, 32 % of the code is recognisable directly. Data formats are the same, places differ. So data can be
moved by a program; each piece of our code must be fitted again.

## Found

| | 2004, Europe | Worldwide Edition | Proof |
|---|---|---|---|
| Cards | 1138 | 1086; 1014 names in both | counted |
| Card number -> ID | 0x08099A64, Konami's IDs | 0x08833C80, IDs of its own | effect table fits |
| Values, u32, same format | 0x08663A00 | 0x08832B84 | 759 of 759 shared monsters have the same ATK and DEF |
| Pictures, 72x80, 4320 bytes | 0x080BDC4C | 0x083961E4 (card 0) | looked at |
| Their palettes, 128 bytes | 0x0809A34C | 0x08810C04 (card 0) | looked at |
| Names | offsets | 64 bytes each; 0x08385524 and 0x0883663C-64 (card 0) | shown in the game |
| Texts | offsets | six tables of 1087 offsets from 0x08953AC0, 0x2000 apart; their bases: open | read |
| Effect table, 24 bytes, same columns | 0x08C4313C, 742 | 0x08232BF4, 425 | 353 of 361 shared cards use the same columns |
| Chain and triggers | 0x0201A660 | 0x02017740 | seen 268 times |
| Player, Life Points | 0x0201BFB0, +4 | 0x02018FE0, +4 | 8000 in a running duel |
| Zones, 0x98 each | 0x0201BFD0 | 0x0201900C | card shown in a running duel |
| From one player to the other | 0x13C4 | 0xD64 | second 8000 there |
| Queue a trigger | 0x0803203C | 0x080272BC | the same but for addresses |
| Raise an event | 0x0805A2E0 | 0x0804F328 | likeness 0.97 |
| Free in the ROM | 3.6 MB | 4.3 MB at 0x08BB422D; another 16 MB by making it larger | counted |

`worldwide/map_engine.py` finds counterparts: 919 routines well matched. Of the 255 places in the game's code that our work uses, 90 are found exactly, for 48 the routine is known, 117 have to be found by hand.

Test: Crimson Avenger's name, values, picture and palette written over Armored Lizard, put into the first zone of a running duel: field line and card view show it rightly (PASS; its text was not moved).

## Proposed stages (replaced by the Expanded Championship plan, see `worldwide/audit/`)

Each ends in a ROM that can be played. The result is a second game beside the 2004 one, with its own save.

| Stage | What | Kind of work | Expected difficulty |
|---|---|---|---|
| 1 | The 43 new cards without effects of their own (names, texts, pictures, values), 481 of 506 changed values | data | low |
| 2 | Small card pictures in duels, the 24 animations | code fitted again, art as it is | middle: screens, video memory and field position differ |
| 3 | The new cards' effects | code fitted again, card by card | middle to high |
| 4 | Convergence Summoning, frames, bosses' effects | code; many menus | high |
| 5 | Starter decks and opponents' decks, written for this game's own characters | data, once the deck format is found | open |

Three of the 43 new cards stand in the place of cards that this game lacks and need another place.
Until stage 3 the new cards would be weaker than their text says; stage 1 would therefore say so in the text or leave these cards out of packs.

Not proposed: Convergence Championship, Shadow Encounters, Duelist Cup. They are built into the 2004 campaign's menus; Worldwide Edition has its own map, days and tournaments.
The boss music comes from this game and needs nothing. The phone and Deck apps run only the 2004 game; Worldwide Edition would be a ROM for emulators.
