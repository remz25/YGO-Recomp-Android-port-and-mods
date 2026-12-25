# WWE Expanded Championship: baseline audit (Phase 0)

No ROM was changed and no feature was built. Every finding carries its evidence:
**[ROM]** read from the code or data, or by running the ROM's own routine in a CPU emulator;
**[SEEN]** seen in the running game (mGBA; memory and save data were set by hand in some tests);
**[INFERRED]** likely, not proven; **[UNKNOWN]**.

## Answer in short

| Part of the plan | Possible? | Main point |
|---|---|---|
| Shared event state and weekly overview | yes | 24 KB of the save chip is unused |
| Existing tournaments kept | yes | they stay as they are; the Grand Championship avoids cup weeks |
| Grand Championship, 8 players | yes | the game has no brackets or tables, so that part is new; best-of-three exists |
| Shadow Encounters | yes | all nine proposed bosses are already characters in this game |
| Field Spell active before the first action | yes, **seen working** | the background and the ATK change come with it |
| 26 Convergence Monsters as *additional* cards | very likely | room in the save, the IDs and the ROM; one list in the deck editor must move |
| Convergence Summon by the player | very likely | nearly all routines the 2004 version uses exist here |
| Convergence Summon by the computer | open | to be proven in Phase 5 |
| Exclusive to boss packs | yes | two routes draw from *all* cards and must be blocked |

## The ROM

| | |
|---|---|
| Title, code | `YUGIOHWWE`, `AYWEA4` (USA), 16 MB, languages: English, Japanese, German, French, Italian, Spanish |
| SHA-1 | `53d4ae06d1b605f8925c53d6c585478d73ff55c0` |
| MD5, CRC32 | `1e52d66f5f8a7c4f207d80ba4fccf55e`, `39b5e771` |
| Save type | SRAM, 32 KB |

There is no source project for this game: the starting point is the plain ROM. The planned build is a patcher in Python with
ARM routines, as for the plain 2004 ROM. The ROM never goes into the repository.

Repeat the checks: `python3 worldwide/audit_rom.py worldwide_edition.gba` (13 of 13 passed). It runs the ROM's own routines.

## Compared with the 2004 game

Same engine, compiled anew [ROM]. **No address, card number or ID of the 2004 game is valid here.** `worldwide/map_engine.py` proposes
counterparts of routines; each one has to be checked before use. Tables with the same meaning have other sizes and places.

## Documents

* `WE_CARD_DATABASE_AND_CAPACITY.md`: cards, space, every way to get a card, screens' limits
* `WE_CALENDAR_AND_EVENT_FLOW.md`: days, events, tournaments, duel results, proposed event system
* `WE_SAVE_DATA_MAP.md`: save layout and where new data goes
* `WE_EFFECT_AND_SUMMON_FEASIBILITY.md`: engine, Field Spells, Convergence, computer opponents
* `WE_IMPLEMENTATION_RISKS.md`: risks, order of phases, decisions, proposed prototype
* `WE_OPPONENT_DECKS.md`: all 26 decks

## Seen in the running game

| Test | Result |
|---|---|
| Hand-made save with a chosen date starts by "Continue"; day and tournament marker match | PASS |
| Day 49 opens with the Ghouls' announcement | PASS |
| Won duel: record of the opponent, +5 points, next day, choice of pack, save | PASS |
| Switched off after the win, before the pack: win kept, pack **lost** | PASS (this is how the original behaves) |
| Yami put on the opponent's side at the start of a duel, face-up, with its background | PASS |
| ATK with Yami: Summoned Skull 2500 to 2700, Mystical Elf 800 to 1000, Dancing Fairy 1700 to 1500, Battle Ox unchanged | PASS (ROM's own routine on that duel's memory) |
| The computer Fusion Summons (Ishizu, St. Joan) | PASS |
| Cup rounds, Ghouls duels, Target Week, trade, passwords played through | NOT TESTED |
| Real GBA, link cable, Steam Deck, phone | NOT TESTED |
